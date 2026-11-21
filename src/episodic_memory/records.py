"""Explicit records and project-scoped literal FTS5 retrieval, with no model calls."""

from pathlib import Path
import re
import sqlite3

from . import _database as db
from . import _record_database as record_db
from .errors import BudgetExceeded, InvalidInput, ProjectMismatch, StorageCorrupt
from .record_types import Record, RecordConfig, RecordInput, RetrievalMatch, SourceRef
from .store import Store
from .types import identifier, integer, text


def _literal_query(query: str, max_bytes: int) -> str:
    text(query, max_bytes)
    terms = re.findall(r'[^\W_]+', query, flags=re.UNICODE)
    return ' AND '.join('"' + term + '"' for term in terms)


class RecordStore(Store):
    """Schema-2 store; opening an existing schema-1 file never upgrades it.

    Inherited source-event behavior is unchanged. All records are caller assertions.
    Use upgrade_to_records explicitly, with all application connections closed.
    """

    config: RecordConfig

    def __init__(self, path: str | Path, *, config: RecordConfig | None = None,
                 api_version: int = 1) -> None:
        if config is None:
            config = RecordConfig()
        if not isinstance(config, RecordConfig):
            raise InvalidInput('RecordConfig required')
        super().__init__(path, config=config, api_version=api_version)

    @staticmethod
    def _initialize(connection: sqlite3.Connection, timeout_ms: int) -> None:
        record_db.initialize(connection, timeout_ms)

    def _record_row(self, project_id: str, record_id: str) -> tuple:
        row = self._connection.execute(
            'SELECT * FROM records WHERE project_id=? AND record_id=?',
            (project_id, record_id)
        ).fetchone()
        if row is None:
            if self._connection.execute('SELECT 1 FROM records WHERE record_id=?',
                                        (record_id,)).fetchone() is not None:
                raise ProjectMismatch('record belongs to another project')
            raise InvalidInput('unknown record')
        return row

    def _load_record(self, row: tuple) -> Record:
        project_id, record_id, kind, wording, polarity, state, fingerprint = row
        sources = tuple(SourceRef(*source) for source in self._connection.execute(
            'SELECT event_id, start, end FROM record_sources '
            'WHERE project_id=? AND record_id=? ORDER BY event_id COLLATE BINARY',
            (project_id, record_id)
        ).fetchall())
        old = self._connection.execute(
            'SELECT old_record_id FROM supersessions WHERE project_id=? AND new_record_id=?',
            (project_id, record_id)
        ).fetchone()
        new = self._connection.execute(
            'SELECT new_record_id FROM supersessions WHERE project_id=? AND old_record_id=?',
            (project_id, record_id)
        ).fetchone()
        try:
            identifier(project_id)
            if state not in ('active', 'provisional', 'superseded') or (state == 'superseded') != (new is not None):
                raise InvalidInput('inconsistent stored state')
            RecordInput(record_id, kind, wording, sources, polarity,
                        'active' if state == 'superseded' else state, fingerprint,
                        old[0] if old else None).validate()
        except (InvalidInput, BudgetExceeded):
            raise StorageCorrupt('invalid stored record') from None
        return Record(project_id, record_id, kind, wording, polarity, state, fingerprint,
                      sources, old[0] if old else None, new[0] if new else None)

    def put_records(self, project_id: str,
                    records: list[RecordInput] | tuple[RecordInput, ...]) -> tuple[Record, ...]:
        """Atomically insert new records/lineage/index entries and explicit replacements.

        IDs cannot be reused, even for identical content. At most 100 records and
        100 unique event sources per record. Replacement targets must preexist this batch.
        """
        self._check_open()
        identifier(project_id)
        if not isinstance(records, (tuple, list)) or not records:
            raise InvalidInput('nonempty record list or tuple required')
        if len(records) > self.config.max_batch_events:
            raise BudgetExceeded('record batch exceeds limit')
        batch = tuple(records)
        ids, targets = set(), set()
        for item in batch:
            if not isinstance(item, RecordInput):
                raise InvalidInput('RecordInput required')
            item.validate()
            if item.record_id in ids or (item.supersedes is not None and item.supersedes in targets):
                raise InvalidInput('duplicate record ID or replacement target')
            ids.add(item.record_id)
            if item.supersedes is not None:
                targets.add(item.supersedes)
        if ids & targets:
            raise InvalidInput('replacement targets must preexist the batch')
        with db.sqlite_errors(), db.transaction(self._connection):
            self._project(project_id)
            for item in batch:
                if self._connection.execute(
                    'SELECT 1 FROM records WHERE project_id=? AND record_id=?',
                    (project_id, item.record_id)
                ).fetchone() is not None:
                    raise InvalidInput('record ID already exists')
                for source in item.sources:
                    row = self._connection.execute(
                        'SELECT * FROM events WHERE project_id=? AND event_id=?',
                        (project_id, source.event_id)
                    ).fetchone()
                    if row is None:
                        if self._connection.execute('SELECT 1 FROM events WHERE event_id=?',
                                                    (source.event_id,)).fetchone() is not None:
                            raise ProjectMismatch('source belongs to another project')
                        raise InvalidInput('unknown source event')
                    event = self._event(row)
                    if source.end is not None and source.end > len(event.payload):
                        raise InvalidInput('source span outside event text')
                if item.supersedes is not None:
                    old = self._load_record(self._record_row(project_id, item.supersedes))
                    if old.state == 'superseded':
                        raise InvalidInput('replacement target already superseded')
            for item in batch:
                self._connection.execute('INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?)',
                                         (project_id, item.record_id, item.kind, item.text,
                                          item.polarity, item.state, item.repository_fingerprint))
                for source in item.sources:
                    self._connection.execute('INSERT INTO record_sources VALUES (?, ?, ?, ?, ?)',
                                             (project_id, item.record_id, source.event_id, source.start, source.end))
                if item.supersedes is not None:
                    self._connection.execute('INSERT INTO supersessions VALUES (?, ?, ?)',
                                             (project_id, item.supersedes, item.record_id))
                    self._connection.execute(
                        "UPDATE records SET state='superseded' WHERE project_id=? AND record_id=?",
                        (project_id, item.supersedes)
                    )
            return tuple(self._load_record(self._record_row(project_id, item.record_id)) for item in batch)

    def get_record(self, project_id: str, record_id: str) -> Record:
        """Read exact stored metadata, including superseded/provisional history."""
        self._check_open()
        identifier(project_id)
        identifier(record_id)
        with db.sqlite_errors(), db.transaction(self._connection, write=False):
            self._project(project_id)
            return self._load_record(self._record_row(project_id, record_id))

    def retrieve(self, project_id: str, query: str, *, current_fingerprint: str | None = None,
                 limit: int | None = None, include_stale: bool = False,
                 include_provisional: bool = False) -> tuple[RetrievalMatch, ...]:
        """Literal alphanumeric terms ANDed together, not executable FTS syntax.

        Default limit is the configured cap (50 initially). Always excludes superseded
        records. Foreign/stale/provisional filtering happens before ranking and LIMIT.
        """
        self._check_open()
        identifier(project_id)
        literal = _literal_query(query, self.config.max_query_bytes)
        if limit is None:
            limit = self.config.max_results
        integer(limit, 1, self.config.max_results)
        if type(include_stale) is not bool or type(include_provisional) is not bool:
            raise InvalidInput('retrieval flags must be booleans')
        if current_fingerprint is not None:
            text(current_fingerprint, 256, nonempty=True)
        with db.sqlite_errors(), db.transaction(self._connection, write=False):
            self._project(project_id)
            return self._retrieve_snapshot(project_id, literal, current_fingerprint, limit,
                                           include_stale, include_provisional)

    def _retrieve_snapshot(self, project_id: str, literal: str,
                           current_fingerprint: str | None, limit: int,
                           include_stale: bool = False,
                           include_provisional: bool = False) -> tuple[RetrievalMatch, ...]:
        """Internal shared query; caller validates inputs and owns the read snapshot."""
        if not literal:
            return ()
        rows = self._connection.execute('''
            SELECT r.*, bm25(record_fts) AS score FROM record_fts
            JOIN records AS r ON r.rowid=record_fts.rowid
            WHERE record_fts MATCH ? AND r.project_id=?
              AND (r.state='active' OR (? AND r.state='provisional'))
              AND (? OR r.repository_fingerprint IS NULL OR r.repository_fingerprint=?)
            ORDER BY score ASC, r.record_id COLLATE BINARY ASC LIMIT ?''',
            (literal, project_id, include_provisional, include_stale, current_fingerprint, limit)
        ).fetchall()
        return tuple(RetrievalMatch(self._load_record(row[:-1]), row[-1],
                                   row[6] is not None and row[6] != current_fingerprint)
                     for row in rows)

    def check_integrity(self) -> None:
        """Explicit structural/lineage/FTS consistency check, not repair or truth validation."""
        self._check_open()
        with db.sqlite_errors(), db.transaction(self._connection):
            record_db.schema_state(self._connection)
            record_db.check_integrity(self._connection)
