"""Schema-v2 creation/validation and explicitly requested v1 upgrade."""

from functools import lru_cache
from pathlib import Path
import sqlite3

from . import _database as db
from .errors import InvalidInput, SchemaIncompatible, StorageCorrupt
from .types import Config

RECORD_DDL = (
    '''CREATE TABLE records (
        project_id TEXT NOT NULL,
        record_id TEXT NOT NULL,
        kind TEXT NOT NULL CHECK(kind IN ('constraint','fact','decision','note','requirement','observation','hypothesis')),
        text TEXT NOT NULL CHECK(length(CAST(text AS BLOB)) <= 65536),
        polarity TEXT NOT NULL CHECK(polarity IN ('affirmed','negated','unknown')),
        state TEXT NOT NULL CHECK(state IN ('active','provisional','superseded')),
        repository_fingerprint TEXT,
        PRIMARY KEY (project_id, record_id),
        FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE RESTRICT
    )''',
    '''CREATE TABLE record_sources (
        project_id TEXT NOT NULL,
        record_id TEXT NOT NULL,
        event_id TEXT NOT NULL,
        start INTEGER,
        end INTEGER,
        CHECK((start IS NULL AND end IS NULL) OR
              (start IS NOT NULL AND end IS NOT NULL AND typeof(start)='integer'
               AND typeof(end)='integer' AND start >= 0 AND end > start AND end <= 65536)),
        PRIMARY KEY (project_id, record_id, event_id),
        FOREIGN KEY (project_id, record_id) REFERENCES records(project_id, record_id) ON DELETE RESTRICT,
        FOREIGN KEY (project_id, event_id) REFERENCES events(project_id, event_id) ON DELETE RESTRICT
    )''',
    '''CREATE TABLE supersessions (
        project_id TEXT NOT NULL,
        old_record_id TEXT NOT NULL,
        new_record_id TEXT NOT NULL,
        CHECK(old_record_id != new_record_id),
        PRIMARY KEY (project_id, old_record_id),
        UNIQUE (project_id, new_record_id),
        FOREIGN KEY (project_id, old_record_id) REFERENCES records(project_id, record_id) ON DELETE RESTRICT,
        FOREIGN KEY (project_id, new_record_id) REFERENCES records(project_id, record_id) ON DELETE RESTRICT
    )''',
    "CREATE VIRTUAL TABLE record_fts USING fts5(text, content='records', content_rowid='rowid', tokenize='unicode61')",
    '''CREATE TRIGGER records_insert AFTER INSERT ON records BEGIN
        INSERT INTO record_fts(rowid, text) VALUES (new.rowid, new.text);
    END''',
    '''CREATE TRIGGER records_delete AFTER DELETE ON records BEGIN
        INSERT INTO record_fts(record_fts, rowid, text) VALUES ('delete', old.rowid, old.text);
    END''',
    '''CREATE TRIGGER records_text_update AFTER UPDATE OF text ON records BEGIN
        INSERT INTO record_fts(record_fts, rowid, text) VALUES ('delete', old.rowid, old.text);
        INSERT INTO record_fts(rowid, text) VALUES (new.rowid, new.text);
    END''',
)


def _objects(connection: sqlite3.Connection) -> list[tuple]:
    return connection.execute(
        "SELECT type, name, sql FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*' ORDER BY name"
    ).fetchall()


@lru_cache(maxsize=1)
def _expected() -> tuple[tuple, ...]:
    """Include actual FTS shadow DDL for the linked SQLite build."""
    connection = sqlite3.connect(':memory:', isolation_level=None)
    try:
        for statement in (*db.DDL, *RECORD_DDL):
            connection.execute(statement)
        return tuple(_objects(connection))
    finally:
        connection.close()


def schema_state(connection: sqlite3.Connection) -> bool:
    app = connection.execute('PRAGMA application_id').fetchone()[0]
    version = connection.execute('PRAGMA user_version').fetchone()[0]
    objects = _objects(connection)
    if app == 0 and version == 0 and not objects:
        return True
    if app != db.APPLICATION_ID or version != 2 or tuple(objects) != _expected():
        raise SchemaIncompatible('RecordStore requires schema 2; upgrade schema 1 explicitly')
    if connection.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
        raise StorageCorrupt('database integrity check failed')
    if connection.execute('PRAGMA foreign_key_check').fetchone() is not None:
        raise StorageCorrupt('database ownership check failed')
    return False


def check_integrity(connection: sqlite3.Connection) -> None:
    """Called under a write transaction; validates index against external content."""
    connection.execute("INSERT INTO record_fts(record_fts, rank) VALUES ('integrity-check', 1)")
    bad = connection.execute('''SELECT 1 FROM records AS r WHERE
        NOT EXISTS (SELECT 1 FROM record_sources AS s
                    WHERE s.project_id=r.project_id AND s.record_id=r.record_id)
        OR (r.state='superseded') != EXISTS (
            SELECT 1 FROM supersessions AS x WHERE x.project_id=r.project_id
            AND x.old_record_id=r.record_id) LIMIT 1''').fetchone()
    if bad is not None:
        raise StorageCorrupt('record lineage or state inconsistent')


def initialize(connection: sqlite3.Connection, timeout_ms: int) -> None:
    schema_state(connection)  # Version 1 is rejected without journal/schema mutation.
    db.configure(connection, timeout_ms)
    with db.transaction(connection):
        if schema_state(connection):
            for statement in (*db.DDL, *RECORD_DDL):
                connection.execute(statement)
            connection.execute(f'PRAGMA application_id={db.APPLICATION_ID}')
            connection.execute('PRAGMA user_version=2')
        check_integrity(connection)


def upgrade_to_records(path: str | Path, *, config: Config | None = None) -> None:
    """Explicit, one-way, transactional v1 -> v2 upgrade; caller must close stores.

    Requires an existing valid v1 file. It never creates or upgrades on ordinary open.
    Caller must arrange exclusive application ownership (including external processes).
    """
    from .store import _path
    if config is None:
        config = Config()
    if not isinstance(config, Config):
        raise InvalidInput('Config required')
    config.__post_init__()
    with db.sqlite_errors():
        target = _path(path)
        if not target.is_file():
            raise InvalidInput('upgrade requires an existing database')
        db.capabilities()
        # mode=rw prevents creation if a file disappears after the path check.
        connection = sqlite3.connect(target.as_uri() + '?mode=rw', uri=True,
                                     isolation_level=None, timeout=config.busy_timeout_ms / 1000)
        try:
            if db.schema_state(connection):
                raise SchemaIncompatible('upgrade requires initialized schema 1')
            db.configure(connection, config.busy_timeout_ms)
            with db.transaction(connection):
                if db.schema_state(connection):
                    raise SchemaIncompatible('upgrade requires initialized schema 1')
                for statement in RECORD_DDL:
                    connection.execute(statement)
                connection.execute('PRAGMA user_version=2')
                check_integrity(connection)
        finally:
            connection.close()
