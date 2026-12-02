"""Adapter-only schema-3 read view; no migrations, FTS writes or core changes."""
from dataclasses import asdict
import json
import sqlite3

from episodic_memory import (CheckpointStore, BudgetExceeded, InvalidInput,
    ProjectMismatch, SchemaIncompatible, StorageCorrupt)
from episodic_memory import _database as db, _checkpoint_database as checkpoint_db
from episodic_memory.record_types import RecordConfig, RECORD_KINDS, POLARITIES
from episodic_memory.store import _path
from episodic_memory.types import identifier, integer, text

MAX_SQL_STEPS = 5_000_000
PROGRESS_INTERVAL = 1000
MAX_CURSOR_BYTES = 1024
ORDER = 'record_id_asc'
STATES = ('all', 'active', 'provisional', 'superseded')
INVENTORY_SQL = '''SELECT record_id, kind, polarity, state, repository_fingerprint
    FROM records WHERE project_id=? AND record_id>?
    ORDER BY record_id COLLATE BINARY LIMIT ?'''


def cursor_text(project, state, after):
    return json.dumps({'format_version': 1, 'project_id': project, 'state': state,
        'order': ORDER, 'after_id': after}, sort_keys=True, separators=(',', ':'))


def cursor_position(cursor, project, state):
    text(cursor, MAX_CURSOR_BYTES, nonempty=True)
    try:
        value = json.loads(cursor)
    except (ValueError, RecursionError):
        raise InvalidInput('invalid inventory cursor') from None
    if (type(value) is not dict or set(value) !=
            {'format_version', 'project_id', 'state', 'order', 'after_id'}
            or type(value['format_version']) is not int or value['format_version'] != 1):
        raise InvalidInput('invalid inventory cursor')
    identifier(value['project_id']); identifier(value['after_id'])
    if value['order'] != ORDER or value['state'] != state:
        raise InvalidInput('incompatible inventory cursor')
    if value['project_id'] != project:
        raise ProjectMismatch('cursor belongs to another project')
    if cursor != cursor_text(project, state, value['after_id']):
        raise InvalidInput('noncanonical inventory cursor')
    return value['after_id']


class InspectionStore(CheckpointStore):
    """Internal read-only view reusing pinned schema/record validation helpers.

    The ordinary core constructor initializes writable connections. This separate
    constructor opens mode=ro, validates existing schema 3 and never initializes
    or checks FTS by issuing a write. Use only as a context manager: the cumulative
    progress budget includes validation and all subsequent reads in that call.
    """
    def __init__(self, path):
        self.config = RecordConfig()
        self._closed = True
        self._steps = 0
        self._exhausted = False
        if MAX_SQL_STEPS <= 0:
            raise BudgetExceeded('inspection SQL work limit')
        with db.sqlite_errors():
            target = _path(path)
            self.environment = db.capabilities()
            self._connection = sqlite3.connect(target.as_uri() + '?mode=ro', uri=True,
                isolation_level=None, timeout=self.config.busy_timeout_ms / 1000)
            try:
                self._connection.set_progress_handler(self._progress, PROGRESS_INTERVAL)
                self._connection.execute('PRAGMA query_only=ON')
                if checkpoint_db.schema_state(self._connection):
                    raise SchemaIncompatible('inspection requires initialized schema 3')
            except BaseException:
                self._connection.close()
                if self._exhausted:
                    raise BudgetExceeded('inspection SQL work limit') from None
                raise
        self._closed = False

    def _progress(self):
        self._steps += PROGRESS_INTERVAL
        self._exhausted = self._steps >= MAX_SQL_STEPS
        return int(self._exhausted)

    def __exit__(self, exc_type, exc, traceback):
        super().__exit__(exc_type, exc, traceback)
        if self._exhausted:
            raise BudgetExceeded('inspection SQL work limit') from None

    def inventory(self, project, *, state='all', limit=50, order=ORDER, cursor=None):
        self._check_open(); identifier(project); integer(limit, 1, 50)
        if state not in STATES or order != ORDER:
            raise InvalidInput('invalid inventory selection')
        after = '' if cursor is None else cursor_position(cursor, project, state)
        with db.sqlite_errors(), db.transaction(self._connection, write=False):
            self._project(project)
            if after and self._connection.execute(
                    'SELECT 1 FROM records WHERE project_id=? AND record_id=?',
                    (project, after)).fetchone() is None:
                raise InvalidInput('inventory cursor boundary missing')
            rows = self._connection.execute(INVENTORY_SQL, (project, after, limit + 1)).fetchall()
            window = rows[:limit]
            records = []
            for rid, kind, polarity, lifecycle, fingerprint in window:
                try:
                    identifier(rid)
                    if kind not in RECORD_KINDS or polarity not in POLARITIES or lifecycle not in STATES[1:]:
                        raise InvalidInput('invalid record metadata')
                    if fingerprint is not None: text(fingerprint, 256, nonempty=True)
                except (InvalidInput, BudgetExceeded):
                    raise StorageCorrupt('invalid inventory metadata') from None
                if state == 'all' or lifecycle == state:
                    records.append({'record_id': rid, 'kind': kind, 'polarity': polarity,
                                    'state': lifecycle, 'repository_fingerprint': fingerprint})
            more = len(rows) > limit
            return {'format_version': 1, 'state': state, 'order': order, 'limit': limit,
                    'scanned_count': len(window), 'records': records,
                    'next_cursor': cursor_text(project, state, window[-1][0]) if more else None,
                    'exhausted': not more, 'consistency': 'per_page_snapshot_not_cross_page'}

    def inspect(self, project, rid):
        self._check_open(); identifier(project); identifier(rid)
        with db.sqlite_errors(), db.transaction(self._connection, write=False):
            self._project(project)
            row = self._record_row(project, rid)  # Preserve existing unknown/foreign errors.
            count = self._connection.execute('SELECT event_id FROM record_sources '
                'WHERE project_id=? AND record_id=? LIMIT 101', (project, rid)).fetchall()
            if len(count) > 100:
                raise StorageCorrupt('record source limit exceeded')
            record = self._load_record(row)  # Native validation and one-hop lineage.
            sources = self._connection.execute('''SELECT s.event_id, e.source_ref, e.episode_id, e.sequence
                FROM record_sources AS s JOIN events AS e
                ON s.project_id=e.project_id AND s.event_id=e.event_id
                WHERE s.project_id=? AND s.record_id=? ORDER BY s.event_id COLLATE BINARY LIMIT 101''',
                (project, rid)).fetchall()
            labels = []; primary_label = None
            for event_id, label, episode, sequence in sources:
                try:
                    if label is not None: text(label, 1024)
                except (InvalidInput, BudgetExceeded):
                    raise StorageCorrupt('invalid source label') from None
                labels.append({'event_id': event_id, 'source_ref': label})
                if episode == 'record:' + rid and sequence == 1:
                    primary_label = label
            return {**asdict(record), 'source_labels': labels,
                    'provenance': {'event_ids': [s.event_id for s in record.sources],
                                   'source_ref': primary_label}}
