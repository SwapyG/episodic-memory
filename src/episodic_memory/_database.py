"""SQLite capability, exact schema identity, and transaction primitives."""

from contextlib import contextmanager
import sqlite3
import sys
from typing import Iterator

from .errors import CapabilityMissing, SchemaIncompatible, StorageBusy
from .errors import StorageCorrupt, StorageFailure

APPLICATION_ID = 0x45504D31
SCHEMA_VERSION = 1
DDL = (
    '''CREATE TABLE projects (
        project_id TEXT PRIMARY KEY NOT NULL,
        repository_identity TEXT NOT NULL,
        created_at TEXT NOT NULL
    )''',
    '''CREATE TABLE episodes (
        project_id TEXT NOT NULL,
        episode_id TEXT NOT NULL,
        created_at TEXT NOT NULL,
        PRIMARY KEY (project_id, episode_id),
        FOREIGN KEY (project_id) REFERENCES projects(project_id) ON DELETE RESTRICT
    )''',
    '''CREATE TABLE events (
        project_id TEXT NOT NULL,
        episode_id TEXT NOT NULL,
        event_id TEXT NOT NULL,
        sequence INTEGER NOT NULL CHECK(typeof(sequence)='integer' AND sequence > 0),
        idempotency_key TEXT NOT NULL,
        kind TEXT NOT NULL CHECK(kind IN ('instruction','observation','action','result','note')),
        payload TEXT NOT NULL CHECK(length(CAST(payload AS BLOB)) <= 65536),
        source_ref TEXT,
        observed_at TEXT,
        ingested_at TEXT NOT NULL,
        repository_fingerprint TEXT,
        schema_version INTEGER NOT NULL CHECK(typeof(schema_version)='integer' AND schema_version=1),
        payload_hash TEXT NOT NULL CHECK(length(payload_hash)=64 AND payload_hash NOT GLOB '*[^0-9a-f]*'),
        PRIMARY KEY (project_id, event_id),
        UNIQUE (project_id, episode_id, sequence),
        UNIQUE (project_id, episode_id, idempotency_key),
        FOREIGN KEY (project_id, episode_id)
            REFERENCES episodes(project_id, episode_id) ON DELETE RESTRICT
    )''',
)


def capabilities() -> tuple[str, str]:
    """Probe the linked library without touching any application database."""
    if sys.version_info < (3, 12):
        raise CapabilityMissing('Python 3.12 or newer is required')
    try:
        connection = sqlite3.connect(':memory:', isolation_level=None)
        try:
            connection.execute('CREATE VIRTUAL TABLE probe USING fts5(text)')
            connection.execute('INSERT INTO probe VALUES (?)', ('fts capability',))
            row = connection.execute(
                'SELECT text FROM probe WHERE probe MATCH ?', ('"capability"',)
            ).fetchone()
            if row != ('fts capability',):
                raise CapabilityMissing('FTS5 probe did not match')
        finally:
            connection.close()
    except sqlite3.Error:
        raise CapabilityMissing('working SQLite FTS5 support is required') from None
    return sys.version.split()[0], sqlite3.sqlite_version


def translated(error: sqlite3.Error) -> Exception:
    code = getattr(error, 'sqlite_errorcode', 0) & 0xff
    if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
        return StorageBusy('storage lock unavailable')
    if code in (sqlite3.SQLITE_CORRUPT, sqlite3.SQLITE_NOTADB):
        return StorageCorrupt('storage corruption detected')
    return StorageFailure('storage operation failed')


@contextmanager
def sqlite_errors() -> Iterator[None]:
    try:
        yield
    except sqlite3.Error as error:
        raise translated(error) from None
    except OSError:
        raise StorageFailure('filesystem operation failed') from None


@contextmanager
def transaction(connection: sqlite3.Connection, *, write: bool = True) -> Iterator[None]:
    """Rollback also on BaseException (interrupts); failed rollback closes connection."""
    connection.execute('BEGIN IMMEDIATE' if write else 'BEGIN')
    try:
        yield
        connection.execute('COMMIT')
    except BaseException:
        try:
            if connection.in_transaction:
                connection.execute('ROLLBACK')
        except sqlite3.Error:
            connection.close()
            raise StorageFailure('rollback failed; connection closed') from None
        raise


def schema_state(connection: sqlite3.Connection) -> bool:
    """True means pristine; otherwise validate exact v1 schema, without writes."""
    application_id = connection.execute('PRAGMA application_id').fetchone()[0]
    version = connection.execute('PRAGMA user_version').fetchone()[0]
    objects = connection.execute(
        "SELECT type, name, sql FROM sqlite_schema WHERE name NOT GLOB 'sqlite_*' ORDER BY name"
    ).fetchall()
    if not objects and application_id == 0 and version == 0:
        return True
    expected = sorted([('table', name, sql) for name, sql in zip(
        ('projects', 'episodes', 'events'), DDL
    )], key=lambda item: item[1])
    # Exact accepted DDL intentionally rejects even equivalent third-party schemas.
    if application_id != APPLICATION_ID or version != SCHEMA_VERSION or objects != expected:
        raise SchemaIncompatible('unsupported database identity or structure')
    if connection.execute('PRAGMA quick_check').fetchall() != [('ok',)]:
        raise StorageCorrupt('database integrity check failed')
    if connection.execute('PRAGMA foreign_key_check').fetchone() is not None:
        raise StorageCorrupt('database ownership check failed')
    return False


def configure(connection: sqlite3.Connection, timeout_ms: int) -> None:
    """Apply required settings only after the caller has validated schema identity."""
    connection.execute('PRAGMA foreign_keys=ON')
    connection.execute(f'PRAGMA busy_timeout={timeout_ms}')  # Validated integer only.
    mode = connection.execute('PRAGMA journal_mode=WAL').fetchone()[0]
    connection.execute('PRAGMA synchronous=FULL')
    if (mode != 'wal'
            or connection.execute('PRAGMA foreign_keys').fetchone()[0] != 1
            or connection.execute('PRAGMA synchronous').fetchone()[0] != 2
            or connection.execute('PRAGMA busy_timeout').fetchone()[0] != timeout_ms):
        raise CapabilityMissing('required SQLite connection settings unavailable')


def initialize(connection: sqlite3.Connection, timeout_ms: int) -> None:
    schema_state(connection)  # Reject foreign DB before persistent journal changes.
    configure(connection, timeout_ms)
    with transaction(connection):
        # Recheck after acquiring write lock: another opener may have initialized.
        if schema_state(connection):
            for statement in DDL:
                connection.execute(statement)
            connection.execute(f'PRAGMA application_id={APPLICATION_ID}')
            connection.execute(f'PRAGMA user_version={SCHEMA_VERSION}')
