"""Schema 3 and explicit-only schema 2 -> 3 migration."""

from functools import lru_cache
from pathlib import Path
import sqlite3

from . import _database as db
from . import _record_database as records
from .errors import InvalidInput, SchemaIncompatible, StorageCorrupt
from .types import Config


CHECKPOINT_DDL = (
    '''CREATE TABLE checkpoints (
        project_id TEXT NOT NULL,
        episode_id TEXT NOT NULL,
        checkpoint_id TEXT NOT NULL,
        generation INTEGER NOT NULL CHECK(typeof(generation)='integer' AND generation > 0),
        last_sequence INTEGER NOT NULL CHECK(typeof(last_sequence)='integer' AND last_sequence >= 0),
        repository_fingerprint TEXT NOT NULL CHECK(length(CAST(repository_fingerprint AS BLOB)) BETWEEN 1 AND 256),
        format_version INTEGER NOT NULL CHECK(typeof(format_version)='integer' AND format_version > 0),
        state_json TEXT NOT NULL CHECK(length(CAST(state_json AS BLOB)) <= 65536),
        record_count INTEGER NOT NULL CHECK(typeof(record_count)='integer' AND record_count BETWEEN 0 AND 50),
        boundary_event_id TEXT,
        boundary_payload_hash TEXT,
        payload_hash TEXT NOT NULL CHECK(length(payload_hash)=64 AND payload_hash NOT GLOB '*[^0-9a-f]*'),
        CHECK((last_sequence=0 AND boundary_event_id IS NULL AND boundary_payload_hash IS NULL)
           OR (last_sequence>0 AND boundary_event_id IS NOT NULL AND boundary_payload_hash IS NOT NULL
               AND length(boundary_payload_hash)=64 AND boundary_payload_hash NOT GLOB '*[^0-9a-f]*')),
        PRIMARY KEY (project_id, episode_id, checkpoint_id),
        UNIQUE (project_id, episode_id, generation),
        FOREIGN KEY (project_id, episode_id) REFERENCES episodes(project_id, episode_id) ON DELETE RESTRICT,
        FOREIGN KEY (project_id, boundary_event_id) REFERENCES events(project_id, event_id) ON DELETE RESTRICT
    )''',
    '''CREATE TABLE checkpoint_records (
        project_id TEXT NOT NULL,
        episode_id TEXT NOT NULL,
        checkpoint_id TEXT NOT NULL,
        record_id TEXT NOT NULL,
        PRIMARY KEY (project_id, episode_id, checkpoint_id, record_id),
        FOREIGN KEY (project_id, episode_id, checkpoint_id)
            REFERENCES checkpoints(project_id, episode_id, checkpoint_id) ON DELETE RESTRICT,
        FOREIGN KEY (project_id, record_id) REFERENCES records(project_id, record_id) ON DELETE RESTRICT
    )''',
)


@lru_cache(maxsize=1)
def _expected() -> tuple[tuple, ...]:
    connection = sqlite3.connect(':memory:', isolation_level=None)
    try:
        for statement in (*db.DDL, *records.RECORD_DDL, *CHECKPOINT_DDL):
            connection.execute(statement)
        return tuple(records._objects(connection))
    finally:
        connection.close()


def schema_state(connection: sqlite3.Connection) -> bool:
    app = connection.execute('PRAGMA application_id').fetchone()[0]
    version = connection.execute('PRAGMA user_version').fetchone()[0]
    objects = records._objects(connection)
    if app == 0 and version == 0 and not objects:
        return True
    if app != db.APPLICATION_ID or version != 3 or tuple(objects) != _expected():
        raise SchemaIncompatible('CheckpointStore requires schema 3; upgrade schema 2 explicitly')
    if connection.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
        raise StorageCorrupt('database integrity check failed')
    if connection.execute('PRAGMA foreign_key_check').fetchone() is not None:
        raise StorageCorrupt('database ownership check failed')
    if connection.execute('''SELECT 1 FROM checkpoints GROUP BY project_id, episode_id
            HAVING MIN(generation)!=1 OR MAX(generation)!=COUNT(*) LIMIT 1''').fetchone():
        raise StorageCorrupt('checkpoint generation gap')
    return False


def initialize(connection: sqlite3.Connection, timeout_ms: int) -> None:
    schema_state(connection)
    db.configure(connection, timeout_ms)
    with db.transaction(connection):
        if schema_state(connection):
            for statement in (*db.DDL, *records.RECORD_DDL, *CHECKPOINT_DDL):
                connection.execute(statement)
            connection.execute(f'PRAGMA application_id={db.APPLICATION_ID}')
            connection.execute('PRAGMA user_version=3')
        records.check_integrity(connection)


def upgrade_to_checkpoints(path: str | Path, *, config: Config | None = None) -> None:
    """Upgrade canonical schema 2 only, with all application clients closed.

    Use SQLite backup to preserve the original, including committed WAL content.
    Schema 1 needs the separately explicit upgrade_to_records step first.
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
        connection = sqlite3.connect(target.as_uri() + '?mode=rw', uri=True,
                                     isolation_level=None, timeout=config.busy_timeout_ms / 1000)
        try:
            if records.schema_state(connection):
                raise SchemaIncompatible('upgrade requires initialized schema 2')
            db.configure(connection, config.busy_timeout_ms)
            with db.transaction(connection):
                if records.schema_state(connection):
                    raise SchemaIncompatible('upgrade requires initialized schema 2')
                records.check_integrity(connection)
                for statement in CHECKPOINT_DDL:
                    connection.execute(statement)
                connection.execute('PRAGMA user_version=3')
                schema_state(connection)
        finally:
            connection.close()
