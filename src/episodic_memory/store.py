"""On-demand, thread-confined storage; use a separate Store for each writer."""

from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
from typing import Self
import sqlite3
from uuid import uuid4

from . import _database as db
from .errors import BudgetExceeded, IdempotencyConflict, InvalidInput, ProjectMismatch
from .errors import SchemaIncompatible, SequenceConflict, StorageCorrupt, StorageFailure
from .types import AppendResult, Config, Event, EventInput, MAX_SEQUENCE
from .types import identifier, integer, text, timestamp


def _now() -> str:
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%fZ')


def _path(value: str | Path) -> Path:
    if not isinstance(value, (str, Path)):
        raise InvalidInput('a local filesystem path is required')
    name = str(value)
    if (not name or name == '.' or '\x00' in name or name == ':memory:'
            or '://' in name or name.startswith(('file:', '//', '\\\\'))):
        raise InvalidInput('only ordinary local database files are supported')
    path = Path(value).absolute()
    # Reject visible symlinks; filesystem/mount trust remains the caller's duty.
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise InvalidInput('symlink database paths are unsupported')
    if not path.parent.is_dir() or (path.exists() and not path.is_file()):
        raise InvalidInput('database parent must exist and target must be a file')
    for suffix in ('-wal', '-shm', '-journal'):
        sidecar = Path(str(path) + suffix)
        if sidecar.is_symlink() or (sidecar.exists() and not sidecar.is_file()):
            raise InvalidInput('invalid database sidecar')
    return path


class Store:
    """Version-1 event storage. Caller must use a trusted local filesystem.

    No network, logging, background worker, raw-SQL API, or automatic retries.
    Context manager closes the connection. Methods after close fail explicitly.
    """

    def __init__(self, path: str | Path, *, config: Config | None = None,
                 api_version: int = 1) -> None:
        if type(api_version) is not int or api_version != 1:
            raise SchemaIncompatible('unsupported API contract version')
        if config is None:
            config = Config()
        if not isinstance(config, Config):
            raise InvalidInput('Config instance required')
        config.__post_init__()
        self.config = config
        self._closed = True
        with db.sqlite_errors():
            target = _path(path)
            self.environment = db.capabilities()
            connection = sqlite3.connect(
                str(target), isolation_level=None, timeout=config.busy_timeout_ms / 1000
            )
            try:
                self._initialize(connection, config.busy_timeout_ms)
            except BaseException:
                connection.close()
                raise
        self._connection = connection
        self._closed = False

    @staticmethod
    def _initialize(connection: sqlite3.Connection, timeout_ms: int) -> None:
        db.initialize(connection, timeout_ms)

    def __enter__(self) -> Self:
        self._check_open()
        return self

    def __exit__(self, exc_type: object, exc: object, traceback: object) -> None:
        self.close()

    def close(self) -> None:
        if not self._closed:
            with db.sqlite_errors():
                self._connection.close()
            self._closed = True

    def _check_open(self) -> None:
        if self._closed:
            raise InvalidInput('store is closed')

    def _project(self, project_id: str) -> None:
        if self._connection.execute(
            'SELECT 1 FROM projects WHERE project_id=?', (project_id,)
        ).fetchone() is None:
            raise InvalidInput('unknown project')

    def _episode(self, project_id: str, episode_id: str) -> None:
        self._project(project_id)
        if self._connection.execute(
            'SELECT 1 FROM episodes WHERE project_id=? AND episode_id=?',
            (project_id, episode_id)
        ).fetchone() is None:
            if self._connection.execute(
                'SELECT 1 FROM episodes WHERE episode_id=?', (episode_id,)
            ).fetchone() is not None:
                raise ProjectMismatch('episode belongs to another project')
            raise InvalidInput('unknown episode')

    def create_project(self, project_id: str, repository_identity: str) -> None:
        self._check_open()
        identifier(project_id)
        text(repository_identity, 1024, nonempty=True)
        with db.sqlite_errors(), db.transaction(self._connection):
            existing = self._connection.execute(
                'SELECT repository_identity FROM projects WHERE project_id=?', (project_id,)
            ).fetchone()
            if existing is not None:
                if existing[0] != repository_identity:
                    raise InvalidInput('project identity cannot be replaced')
                return
            self._connection.execute('INSERT INTO projects VALUES (?, ?, ?)',
                                     (project_id, repository_identity, _now()))

    def create_episode(self, project_id: str, episode_id: str) -> None:
        self._check_open()
        identifier(project_id)
        identifier(episode_id)
        with db.sqlite_errors(), db.transaction(self._connection):
            self._project(project_id)
            self._connection.execute(
                'INSERT INTO episodes VALUES (?, ?, ?) ON CONFLICT(project_id, episode_id) DO NOTHING',
                (project_id, episode_id, _now())
            )

    @staticmethod
    def _event(row: tuple) -> Event:
        event = Event(*row)
        try:
            identifier(event.project_id)
            identifier(event.episode_id)
            identifier(event.event_id)
            integer(event.sequence, 1, MAX_SEQUENCE)
            EventInput(event.idempotency_key, event.kind, event.payload, event.source_ref,
                       event.observed_at, event.repository_fingerprint, event.schema_version).validate(Config())
            timestamp(event.ingested_at)
            if event.payload_hash != sha256(event.payload.encode('utf-8')).hexdigest():
                raise StorageCorrupt('event payload hash mismatch')
        except (InvalidInput, BudgetExceeded, SchemaIncompatible):
            raise StorageCorrupt('invalid stored event') from None
        return event

    def append_events(self, project_id: str, episode_id: str,
                      events: list[EventInput] | tuple[EventInput, ...], *,
                      expected_last_sequence: int | None = None) -> AppendResult:
        self._check_open()
        identifier(project_id)
        identifier(episode_id)
        if not isinstance(events, (list, tuple)) or not events:
            raise InvalidInput('a nonempty list or tuple of events is required')
        if len(events) > self.config.max_batch_events:
            raise BudgetExceeded('batch exceeds event limit')
        batch = tuple(events)
        keys: set[str] = set()
        for event in batch:
            if not isinstance(event, EventInput):
                raise InvalidInput('EventInput required')
            event.validate(self.config)
            if event.idempotency_key in keys:
                raise InvalidInput('duplicate batch idempotency key')
            keys.add(event.idempotency_key)
        if expected_last_sequence is not None:
            integer(expected_last_sequence, 0, MAX_SEQUENCE)
        with db.sqlite_errors(), db.transaction(self._connection):
            self._episode(project_id, episode_id)
            resolved: list[Event | None] = []
            for item in batch:
                row = self._connection.execute(
                    'SELECT * FROM events WHERE project_id=? AND episode_id=? AND idempotency_key=?',
                    (project_id, episode_id, item.idempotency_key)
                ).fetchone()
                existing = self._event(row) if row is not None else None
                if existing is not None:
                    stored = EventInput(existing.idempotency_key, existing.kind, existing.payload,
                                        existing.source_ref, existing.observed_at,
                                        existing.repository_fingerprint, existing.schema_version)
                    if stored != item:
                        raise IdempotencyConflict('idempotency key content differs')
                resolved.append(existing)
            last = self._connection.execute(
                'SELECT COALESCE(MAX(sequence),0) FROM events WHERE project_id=? AND episode_id=?',
                (project_id, episode_id)
            ).fetchone()[0]
            if any(item is None for item in resolved):
                if expected_last_sequence is not None and last != expected_last_sequence:
                    raise SequenceConflict('episode sequence differs')
                if last + resolved.count(None) > MAX_SEQUENCE:
                    raise StorageFailure('episode sequence exhausted')
                for index, item in enumerate(batch):
                    if resolved[index] is not None:
                        continue
                    last += 1
                    values = (project_id, episode_id, uuid4().hex, last,
                              item.idempotency_key, item.kind, item.payload, item.source_ref,
                              item.observed_at, _now(), item.repository_fingerprint,
                              item.schema_version, sha256(item.payload.encode('utf-8')).hexdigest())
                    self._connection.execute(
                        'INSERT INTO events VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)', values
                    )
                    resolved[index] = Event(*values)
            committed = tuple(item for item in resolved if item is not None)
            return AppendResult(committed, max(item.sequence for item in committed))

    def read_events(self, project_id: str, episode_id: str, *,
                    after_sequence: int = 0, limit: int = 100) -> tuple[Event, ...]:
        """Exact ordered source rows, not search. Page via the last returned sequence."""
        self._check_open()
        identifier(project_id)
        identifier(episode_id)
        integer(after_sequence, 0, MAX_SEQUENCE)
        integer(limit, 1, 100)
        with db.sqlite_errors(), db.transaction(self._connection, write=False):
            self._episode(project_id, episode_id)
            rows = self._connection.execute(
                'SELECT * FROM events WHERE project_id=? AND episode_id=? AND sequence>? '
                'ORDER BY sequence LIMIT ?', (project_id, episode_id, after_sequence, limit)
            ).fetchall()
            return tuple(self._event(row) for row in rows)
