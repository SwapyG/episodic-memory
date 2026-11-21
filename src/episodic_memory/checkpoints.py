"""Transactional continuation state; no filesystem restoration or agent execution."""

from dataclasses import replace
import json
import sqlite3

from . import _database as db
from . import _record_database as records_db
from . import _checkpoint_database as checkpoint_db
from .checkpoint_types import Checkpoint, ResumeCursor, ResumeResult, record_ids, state_json
from .errors import (
    BudgetExceeded, CheckpointMissing, GenerationConflict, IdempotencyConflict,
    IneligibleRecord, InvalidInput, ProjectMismatch, SchemaIncompatible,
    SequenceConflict, StaleCheckpoint, StorageCorrupt,
)
from .records import RecordStore
from .types import MAX_SEQUENCE, identifier, integer, text


class CheckpointStore(RecordStore):
    """Schema-3 RecordStore extension. Opening schema 1/2 never upgrades it."""

    @staticmethod
    def _initialize(connection: sqlite3.Connection, timeout_ms: int) -> None:
        checkpoint_db.initialize(connection, timeout_ms)

    def _head(self, project_id: str, episode_id: str) -> int:
        return self._connection.execute(
            'SELECT COALESCE(MAX(sequence),0) FROM events WHERE project_id=? AND episode_id=?',
            (project_id, episode_id)).fetchone()[0]

    def _boundary(self, project_id: str, episode_id: str, sequence: int) -> tuple:
        if sequence == 0:
            return None, None
        row = self._connection.execute(
            'SELECT * FROM events WHERE project_id=? AND episode_id=? AND sequence=?',
            (project_id, episode_id, sequence)).fetchone()
        if row is None:
            raise StorageCorrupt('checkpoint event boundary is missing')
        event = self._event(row)
        return event.event_id, event.payload_hash

    def _latest_row(self, project_id: str, episode_id: str) -> tuple | None:
        return self._connection.execute(
            'SELECT * FROM checkpoints WHERE project_id=? AND episode_id=? '
            'ORDER BY generation DESC LIMIT 1', (project_id, episode_id)).fetchone()

    def _load_checkpoint(self, row: tuple) -> Checkpoint:
        (project, episode, checkpoint_id, generation, sequence, fingerprint, version,
         state, count, boundary_id, boundary_hash, digest) = row
        if type(version) is not int or version != 1:
            raise SchemaIncompatible('unsupported checkpoint serialization format')
        try:
            for value in (project, episode, checkpoint_id):
                identifier(value)
            integer(generation, 1, MAX_SEQUENCE)
            integer(sequence, 0, MAX_SEQUENCE)
            integer(count, 0, 50)
            text(fingerprint, 256, nonempty=True)
            text(state, 65536)
            value = json.loads(state)
            if type(value) is not dict or set(value) != {'pending_steps', 'caller_state'}:
                raise InvalidInput('invalid continuation structure')
            if state_json(value['pending_steps'], value['caller_state']) != state:
                raise InvalidInput('noncanonical continuation state')
            ids = tuple(item[0] for item in self._connection.execute(
                'SELECT record_id FROM checkpoint_records WHERE project_id=? AND episode_id=? '
                'AND checkpoint_id=? ORDER BY record_id COLLATE BINARY LIMIT 51',
                (project, episode, checkpoint_id)).fetchall())
            if len(ids) != count or record_ids(ids) != ids:
                raise InvalidInput('incomplete checkpoint references')
            result = Checkpoint(project, episode, checkpoint_id, generation, sequence, ids,
                                state, fingerprint, version, boundary_id, boundary_hash, digest)
            if result.digest() != digest:
                raise InvalidInput('checkpoint digest mismatch')
        except (InvalidInput, BudgetExceeded, ValueError, TypeError, RecursionError):
            raise StorageCorrupt('invalid checkpoint state or integrity metadata') from None
        if self._boundary(project, episode, sequence) != (boundary_id, boundary_hash):
            raise StorageCorrupt('checkpoint boundary integrity mismatch')
        if generation > 1 and self._connection.execute(
            'SELECT 1 FROM checkpoints WHERE project_id=? AND episode_id=? AND generation=?',
            (project, episode, generation - 1)).fetchone() is None:
            raise StorageCorrupt('checkpoint predecessor is missing')
        return result

    def _selected(self, project: str, ids: tuple[str, ...], fingerprint: str, *, resuming: bool):
        result = []
        for record_id in ids:
            try:
                record = self._load_record(self._record_row(project, record_id))
            except (InvalidInput, ProjectMismatch):
                if resuming:
                    raise StorageCorrupt('checkpoint record reference is missing') from None
                raise
            reason = record.state if record.state != 'active' else (
                'stale' if record.repository_fingerprint is not None
                and record.repository_fingerprint != fingerprint else None)
            if reason is not None:
                if resuming:
                    raise StaleCheckpoint('checkpoint record eligibility changed')
                raise IneligibleRecord(record_id, reason)
            result.append(record)
        return tuple(result)

    def checkpoint(self, project_id: str, episode_id: str, checkpoint_id: str, *,
                   expected_generation: int, expected_last_sequence: int,
                   record_ids: list[str] | tuple[str, ...], pending_steps: list[str] | tuple[str, ...],
                   caller_state: dict, repository_fingerprint: str) -> Checkpoint:
        """Atomic append, or exact ID replay before stale generation/head checks.

        Checkpoint IDs are scoped to project/episode. Replay returns historical
        committed fields; it does not certify present-day resumability.
        """
        from .checkpoint_types import record_ids as normalize_ids
        self._check_open()
        for value in (project_id, episode_id, checkpoint_id):
            identifier(value)
        integer(expected_generation, 0, MAX_SEQUENCE - 1)
        integer(expected_last_sequence, 0, MAX_SEQUENCE)
        text(repository_fingerprint, 256, nonempty=True)
        ids = normalize_ids(record_ids)
        state = state_json(pending_steps, caller_state)
        with db.sqlite_errors(), db.transaction(self._connection):
            self._episode(project_id, episode_id)
            old = self._connection.execute(
                'SELECT * FROM checkpoints WHERE project_id=? AND episode_id=? AND checkpoint_id=?',
                (project_id, episode_id, checkpoint_id)).fetchone()
            if old is not None:
                original = self._load_checkpoint(old)
                if (original.generation, original.last_sequence, original.record_ids,
                    original.state_json, original.repository_fingerprint) != (
                        expected_generation + 1, expected_last_sequence, ids, state, repository_fingerprint):
                    raise IdempotencyConflict('checkpoint ID reused with different fields')
                return original
            latest_row = self._latest_row(project_id, episode_id)
            latest = self._load_checkpoint(latest_row) if latest_row is not None else None
            if expected_generation != (latest.generation if latest else 0):
                raise GenerationConflict('checkpoint generation changed')
            if expected_last_sequence != self._head(project_id, episode_id):
                raise SequenceConflict('checkpoint event boundary changed')
            self._selected(project_id, ids, repository_fingerprint, resuming=False)
            boundary_id, boundary_hash = self._boundary(project_id, episode_id, expected_last_sequence)
            result = Checkpoint(project_id, episode_id, checkpoint_id, expected_generation + 1,
                                expected_last_sequence, ids, state, repository_fingerprint, 1,
                                boundary_id, boundary_hash, '')
            result = replace(result, payload_hash=result.digest())
            self._connection.execute('INSERT INTO checkpoints VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)',
                (project_id, episode_id, checkpoint_id, result.generation, expected_last_sequence,
                 repository_fingerprint, 1, state, len(ids), boundary_id, boundary_hash, result.payload_hash))
            for record_id in ids:
                self._connection.execute('INSERT INTO checkpoint_records VALUES (?, ?, ?, ?)',
                                         (project_id, episode_id, checkpoint_id, record_id))
            return result

    def resume(self, project_id: str, episode_id: str, current_fingerprint: str, *,
               limit: int = 100, cursor: ResumeCursor | None = None) -> ResumeResult:
        """Latest generation and a bounded replay page from one read snapshot.

        Follow next_cursor to the fixed replay_until_sequence. A new generation
        between pages yields GenerationConflict; later appends await a new resume.
        Never skips a corrupt/stale latest generation in favor of older history.
        """
        self._check_open()
        identifier(project_id)
        identifier(episode_id)
        text(current_fingerprint, 256, nonempty=True)
        integer(limit, 1, 100)
        if cursor is not None:
            if not isinstance(cursor, ResumeCursor):
                raise InvalidInput('ResumeCursor required')
            for value in (cursor.project_id, cursor.episode_id, cursor.checkpoint_id):
                identifier(value)
            integer(cursor.generation, 1, MAX_SEQUENCE)
            integer(cursor.after_sequence, 0, MAX_SEQUENCE)
            integer(cursor.through_sequence, 0, MAX_SEQUENCE)
            if cursor.project_id != project_id:
                raise ProjectMismatch('cursor belongs to another project')
            if cursor.episode_id != episode_id:
                raise InvalidInput('cursor belongs to another episode')
        with db.sqlite_errors(), db.transaction(self._connection, write=False):
            self._episode(project_id, episode_id)
            row = self._latest_row(project_id, episode_id)
            if row is None:
                raise CheckpointMissing('no checkpoint for episode')
            checkpoint = self._load_checkpoint(row)
            if checkpoint.repository_fingerprint != current_fingerprint:
                raise StaleCheckpoint('repository fingerprint changed')
            selected = self._selected(project_id, checkpoint.record_ids, current_fingerprint, resuming=True)
            head = self._head(project_id, episode_id)
            after, through = checkpoint.last_sequence, head
            if cursor is not None:
                if (cursor.checkpoint_id, cursor.generation) != (checkpoint.checkpoint_id, checkpoint.generation):
                    raise GenerationConflict('checkpoint generation changed during replay')
                after, through = cursor.after_sequence, cursor.through_sequence
                if not checkpoint.last_sequence <= after <= through <= head:
                    raise InvalidInput('cursor sequence outside replay interval')
            if head < checkpoint.last_sequence:
                raise StorageCorrupt('event history precedes checkpoint boundary')
            rows = self._connection.execute(
                'SELECT * FROM events WHERE project_id=? AND episode_id=? AND sequence>? AND sequence<=? '
                'ORDER BY sequence LIMIT ?', (project_id, episode_id, after, through, limit)).fetchall()
            events = tuple(self._event(row) for row in rows)
            if tuple(event.sequence for event in events) != tuple(range(after + 1, after + min(limit, through - after) + 1)):
                raise StorageCorrupt('event replay contains a sequence gap')
            last = events[-1].sequence if events else after
            next_cursor = ResumeCursor(project_id, episode_id, checkpoint.checkpoint_id,
                                       checkpoint.generation, last, through) if last < through else None
            return ResumeResult(checkpoint, selected, events, through, next_cursor)

    def check_integrity(self) -> None:
        """Explicit full structural/hash/reference scan, without repair or freshness assertion."""
        self._check_open()
        with db.sqlite_errors(), db.transaction(self._connection):
            checkpoint_db.schema_state(self._connection)
            records_db.check_integrity(self._connection)
            rows = self._connection.execute('SELECT * FROM checkpoints ORDER BY project_id, episode_id, generation')
            while batch := rows.fetchmany(100):
                for row in batch:
                    self._load_checkpoint(row)
