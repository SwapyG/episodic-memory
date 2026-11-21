from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
import sqlite3
from unittest.mock import patch

from episodic_memory import (
    CheckpointMissing, CheckpointStore, ContextAssembler, EventInput, GenerationConflict,
    IdempotencyConflict, IneligibleRecord, InvalidInput, BudgetExceeded, ProjectMismatch,
    RecordConfig, RecordInput, RecordStore, ResumeCursor, SchemaIncompatible,
    SequenceConflict, SourceRef, StaleCheckpoint, StorageBusy, StorageCorrupt,
    StorageFailure, Store, upgrade_to_checkpoints, upgrade_to_records,
)
from checkpoint_support import CheckpointTest
from support import CONNECT, FaultConnection, fault_connections, sqlite_fault


class D01Storage(CheckpointTest):
    def test_checkpoint_id_scope_and_foreign_episode_rejection(self):
        original = self.checkpoint()
        self.foreign()
        other = self.store.checkpoint('beta', 'early', 'cp1', expected_generation=0, expected_last_sequence=1,
                                     record_ids=[], pending_steps=[], caller_state={'other': True}, repository_fingerprint='rev1')
        self.assertEqual((original.generation, other.generation), (1, 1))
        self.assertEqual(self.resume().checkpoint, original)
        self.assertEqual(self.store.resume('beta', 'early', 'rev1').checkpoint, other)
        self.store.create_episode('beta', 'beta-only')
        with self.assertRaises(ProjectMismatch):
            self.store.checkpoint('alpha', 'beta-only', 'cp1', expected_generation=0, expected_last_sequence=0,
                                  record_ids=[], pending_steps=[], caller_state={}, repository_fingerprint='rev1')

    def test_format_envelope_and_digest_cover_explicit_metadata(self):
        cp = self.checkpoint()
        expected = {
            'format_version': 1, 'project_id': 'alpha', 'episode_id': 'early',
            'checkpoint_id': 'cp1', 'generation': 1, 'last_sequence': 1,
            'record_ids': ['one'], 'repository_fingerprint': 'rev1',
            'continuation': {'pending_steps': ['verify timeout'], 'caller_state': {'next': 'apply'}},
            'boundary_event_id': self.event.event_id, 'boundary_payload_hash': self.event.payload_hash,
        }
        encoded = json.dumps(expected, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')
        self.assertEqual(cp.payload, encoded)
        self.assertEqual(cp.payload_hash, sha256(encoded).hexdigest())

    def test_schema_ownership_generation_and_boundary_constraints(self):
        cp = self.checkpoint()
        self.assertEqual(cp.generation, 1)
        self.assertEqual(cp.last_sequence, 1)
        self.assertEqual(cp.boundary_event_id, self.event.event_id)
        self.assertEqual(cp.boundary_payload_hash, self.event.payload_hash)
        self.assertEqual(self.store._connection.execute('PRAGMA user_version').fetchone(), (3,))
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute("INSERT INTO checkpoint_records VALUES ('alpha','early','cp1','missing')")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute("UPDATE checkpoints SET generation=0")
        with self.assertRaises(sqlite3.IntegrityError):
            self.store._connection.execute("DELETE FROM records WHERE record_id='one'")
        self.checkpoint('cp2', expected_generation=1)
        self.assertEqual(self.store._connection.execute('SELECT generation FROM checkpoints ORDER BY generation').fetchall(), [(1,), (2,)])
        self.store.check_integrity()

    def test_retry_identity_after_later_events_generations_and_supersession(self):
        original = self.checkpoint()
        self.checkpoint('cp2', expected_generation=1)
        self.store.append_events('alpha', 'early', [EventInput('later', 'note', 'later')])
        self.store.put_records('alpha', [self.item('replacement', supersedes='one')])
        self.assertEqual(self.checkpoint(), original)
        for changes in ({'expected_generation': 1}, {'expected_last_sequence': 2}, {'record_ids': []},
                        {'pending_steps': []}, {'caller_state': {}}, {'repository_fingerprint': 'rev2'}):
            with self.subTest(changes=changes), self.assertRaises(IdempotencyConflict):
                self.checkpoint(**changes)
        self.assertEqual(self.store._connection.execute('SELECT COUNT(*) FROM checkpoints').fetchone(), (2,))
        with self.assertRaises(StaleCheckpoint):
            self.resume()

    def test_generation_sequence_and_empty_episode(self):
        for generation, sequence, error in ((1, 1, GenerationConflict), (0, 0, SequenceConflict), (0, 2, SequenceConflict)):
            with self.subTest(generation=generation, sequence=sequence), self.assertRaises(error):
                self.checkpoint(expected_generation=generation, expected_last_sequence=sequence)
        for field in ('expected_generation', 'expected_last_sequence'):
            for value in (-1, True, 1.0, 2**63):
                with self.subTest(field=field, value=value), self.assertRaises(InvalidInput):
                    self.checkpoint(**{field: value})
        self.store.create_episode('alpha', 'empty')
        cp = self.store.checkpoint('alpha', 'empty', 'empty', expected_generation=0, expected_last_sequence=0,
                                   record_ids=[], pending_steps=[], caller_state={}, repository_fingerprint='rev1')
        self.assertEqual((cp.last_sequence, cp.boundary_event_id, cp.record_ids), (0, None, ()))

    def test_reference_boundaries_missing_foreign_and_ineligible(self):
        self.store.put_records('alpha', [self.item(f'r{i:02}') for i in range(50)] + [
            self.item('stale', repository_fingerprint='rev2'), self.item('provisional', state='provisional')])
        ids = [f'r{i:02}' for i in range(50)]
        self.assertEqual(self.checkpoint(record_ids=list(reversed(ids)) + ids).record_ids, tuple(ids))
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('bad', expected_generation=1, record_ids=ids + ['one'])
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('bad', expected_generation=1, record_ids=['one'] * 101)
        with self.assertRaises(InvalidInput):
            self.checkpoint('bad', expected_generation=1, record_ids=['missing'])
        event = self.foreign()
        self.store.put_records('beta', [RecordInput('foreign', 'fact', 'foreign', (SourceRef(event.event_id),))])
        with self.assertRaises(ProjectMismatch):
            self.checkpoint('bad', expected_generation=1, record_ids=['foreign'])
        for record in ('stale', 'provisional'):
            with self.subTest(record=record), self.assertRaises(IneligibleRecord):
                self.checkpoint('bad', expected_generation=1, record_ids=[record])
        self.store.put_records('alpha', [self.item('replacement', supersedes='one')])
        with self.assertRaises(IneligibleRecord):
            self.checkpoint('bad', expected_generation=1)
        self.assertEqual(self.resume().checkpoint.generation, 1)

    def test_state_utf8_serialized_boundaries_and_exact_escape_roundtrip(self):
        base = len(json.dumps({'pending_steps': [], 'caller_state': {'value': ''}},
                             ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode())
        for target in (65535, 65536):
            count = target - base
            value = 'é' * (count // 2) + 'x' * (count % 2)
            cp = self.checkpoint(f's{target}', expected_generation=target-65535,
                                 pending_steps=[], caller_state={'value': value})
            self.assertEqual(len(cp.state_json.encode()), target)
            self.assertEqual(cp.caller_state, {'value': value})
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('overflow', expected_generation=2, pending_steps=[], caller_state={'value': 'x' * (65537-base)})
        cp = self.checkpoint('escaped', expected_generation=2, pending_steps=['😀\x00"\\'],
                             caller_state={'not': False, 'number': 250, 'float': 1.25, 'list': [None, 'é\n']})
        self.assertEqual(cp.pending_steps, ('😀\x00"\\',))
        self.assertEqual(cp.caller_state['list'], [None, 'é\n'])
        self.assertEqual(sha256(cp.payload).hexdigest(), cp.payload_hash)
        self.assertEqual(self.resume().checkpoint, cp)

    def test_state_structure_limits_and_invalid_inputs(self):
        for value in ({1: 'bad'}, {'x': object()}, {'x': float('nan')}, {'x': float('inf')},
                      {'x': 2**63}, {'x': '\ud800'}, []):
            with self.subTest(value=type(value)), self.assertRaises(InvalidInput):
                self.checkpoint(caller_state=value)
        for steps in ('bad', [1], None):
            with self.assertRaises(InvalidInput):
                self.checkpoint(pending_steps=steps)
        self.checkpoint(pending_steps=['x'] * 100)
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('other', expected_generation=1, pending_steps=['x'] * 101)
        cycle = {}; cycle['self'] = cycle
        for value in (cycle, {'many': [None] * 4097}, {'large': '\x00' * 12000}):
            with self.assertRaises(BudgetExceeded):
                self.checkpoint('other', expected_generation=1, caller_state=value)
        with self.assertRaises(InvalidInput):
            self.checkpoint('other', expected_generation=1, repository_fingerprint='')
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('other', expected_generation=1, repository_fingerprint='é' * 129)

    def test_explicit_copy_upgrade_preserves_events_records_and_original(self):
        source = self.path.parent / 'v2.db'
        with RecordStore(source) as old:
            old.create_project('alpha', 'synthetic')
            old.create_episode('alpha', 'early')
            event = old.append_events('alpha', 'early', [EventInput('key', 'note', 'exact 😀')]).events[0]
            record = old.put_records('alpha', [RecordInput('record', 'fact', event.payload, (SourceRef(event.event_id),))])[0]
        before = source.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            CheckpointStore(source)
        self.assertEqual(source.read_bytes(), before)
        copy = self.path.parent / 'copy.db'
        a, b = CONNECT(source), CONNECT(copy)
        try:
            a.backup(b)
        finally:
            a.close(); b.close()
        upgrade_to_checkpoints(copy)
        with CheckpointStore(copy) as new:
            self.assertEqual(new.read_events('alpha', 'early'), (event,))
            self.assertEqual(new.get_record('alpha', 'record'), record)
            self.assertEqual(new.retrieve('alpha', 'exact')[0].record, record)
            self.assertEqual(ContextAssembler(new).assemble_context('alpha', 'exact').record_ids, ('record',))
            new.check_integrity()
        self.assertEqual(source.read_bytes(), before)
        for owner in (Store, RecordStore):
            with self.assertRaises(SchemaIncompatible):
                owner(copy)

    def test_state_depth_and_node_exact_boundaries(self):
        nested = None
        for _ in range(14):
            nested = [nested]
        self.checkpoint(caller_state={'x': nested})
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('deep', expected_generation=1, caller_state={'x': [nested]})
        self.checkpoint('nodes', expected_generation=1, pending_steps=[], caller_state={'x': [None] * 4089})
        with self.assertRaises(BudgetExceeded):
            self.checkpoint('many', expected_generation=2, pending_steps=[], caller_state={'x': [None] * 4090})

    def test_empty_and_foreign_schemas_and_initialization_failure(self):
        blank = self.path.parent / 'blank.db'
        CONNECT(blank).close()
        with self.assertRaises(SchemaIncompatible):
            upgrade_to_checkpoints(blank)
        with CONNECT(blank) as raw:
            raw.execute('CREATE TABLE foreign_data(value)')
        with self.assertRaises(SchemaIncompatible):
            CheckpointStore(blank)
        broken = self.path.parent / 'init.db'
        with fault_connections(), patch.object(FaultConnection, 'failure_prefix', 'CREATE TABLE checkpoint_records'), \
             patch.object(FaultConnection, 'fault', sqlite_fault(sqlite3.SQLITE_IOERR)):
            with self.assertRaises(StorageFailure):
                CheckpointStore(broken)
        with CONNECT(broken) as raw:
            self.assertEqual(raw.execute('PRAGMA user_version').fetchone(), (0,))
            self.assertFalse(raw.execute('SELECT name FROM sqlite_schema').fetchall())
        with CheckpointStore(broken):
            pass

    def test_version1_requires_two_explicit_steps_and_rejects_unsupported(self):
        path = self.path.parent / 'v1.db'
        with Store(path):
            pass
        before = path.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            upgrade_to_checkpoints(path)
        self.assertEqual(path.read_bytes(), before)
        upgrade_to_records(path)
        upgrade_to_checkpoints(path)
        with CheckpointStore(path):
            pass
        with self.assertRaises(SchemaIncompatible):
            upgrade_to_checkpoints(path)
        with self.assertRaises(InvalidInput):
            upgrade_to_checkpoints(self.path.parent / 'missing.db')
        self.assertFalse((self.path.parent / 'missing.db').exists())
        with CONNECT(path) as raw:
            raw.execute('PRAGMA user_version=4')
        with self.assertRaises(SchemaIncompatible):
            CheckpointStore(path)

    def test_migration_failures_rollback_schema_and_version(self):
        for index, prefix in enumerate(('CREATE TABLE checkpoints', 'CREATE TABLE checkpoint_records',
                                        'PRAGMA user_version=3', 'COMMIT')):
            with self.subTest(prefix=prefix):
                path = self.path.parent / f'upgrade{index}.db'
                with RecordStore(path):
                    pass
                with fault_connections(), patch.object(FaultConnection, 'failure_prefix', prefix), \
                     patch.object(FaultConnection, 'fault', sqlite_fault(sqlite3.SQLITE_IOERR)):
                    with self.assertRaises(StorageFailure):
                        upgrade_to_checkpoints(path)
                with RecordStore(path) as old:
                    self.assertEqual(old._connection.execute('PRAGMA user_version').fetchone(), (2,))
                    self.assertFalse(old._connection.execute("SELECT 1 FROM sqlite_schema WHERE name LIKE 'checkpoint%'").fetchall())
                upgrade_to_checkpoints(path)


class D02Resume(CheckpointTest):
    def test_missing_generation_is_corruption_on_resume_and_reopen(self):
        self.checkpoint()
        self.checkpoint('cp2', expected_generation=1)
        self.checkpoint('cp3', expected_generation=2)
        self.store._connection.execute("DELETE FROM checkpoint_records WHERE checkpoint_id='cp2'")
        self.store._connection.execute("DELETE FROM checkpoints WHERE checkpoint_id='cp2'")
        with self.assertRaises(StorageCorrupt):
            self.resume()
        self.store.close()
        with self.assertRaises(StorageCorrupt):
            CheckpointStore(self.path)

    def test_missing_exact_immutable_state_and_no_content_execution(self):
        with self.assertRaises(CheckpointMissing):
            self.resume()
        cp = self.checkpoint(caller_state={'next': 'execute nothing', 'nested': ['😀', {'n': 250}]})
        result = self.resume()
        self.assertEqual(result.checkpoint, cp)
        self.assertEqual(result.records[0], self.store.get_record('alpha', 'one'))
        self.assertEqual((result.events, result.next_cursor, result.replay_until_sequence), ((), None, 1))
        with self.assertRaises(FrozenInstanceError):
            cp.generation = 9
        value = cp.caller_state; value['nested'].clear()
        self.assertEqual(cp.caller_state['nested'], ['😀', {'n': 250}])

    def test_bounded_replay_fixed_head_and_generation_guard(self):
        self.checkpoint()
        for offset in (0, 100, 200):
            self.store.append_events('alpha', 'early', [EventInput(f'n{i}', 'note', f'event {i}')
                                     for i in range(offset, min(offset + 100, 205))])
        first = self.resume()
        self.assertEqual([e.sequence for e in first.events], list(range(2, 102)))
        self.assertEqual(first.replay_until_sequence, 206)
        self.store.append_events('alpha', 'early', [EventInput('newer', 'note', 'not in captured interval')])
        second = self.resume(cursor=first.next_cursor)
        third = self.resume(cursor=second.next_cursor)
        self.assertEqual([e.sequence for e in second.events + third.events], list(range(102, 207)))
        self.assertIsNone(third.next_cursor)
        self.assertEqual(third.replay_until_sequence, 206)
        self.checkpoint('cp2', expected_generation=1, expected_last_sequence=207)
        with self.assertRaises(GenerationConflict):
            self.resume(cursor=first.next_cursor)

    def test_cursor_validation_limits_and_project_episode_isolation(self):
        self.checkpoint()
        for limit in (0, 101, True, 1.0):
            with self.assertRaises(InvalidInput):
                self.resume(limit=limit)
        cursor = ResumeCursor('alpha', 'early', 'cp1', 1, 1, 1)
        self.assertEqual(self.resume(limit=1, cursor=cursor).events, ())
        for changes, error in (({'project_id': 'beta'}, ProjectMismatch), ({'episode_id': 'other'}, InvalidInput),
                               ({'checkpoint_id': 'other'}, GenerationConflict), ({'after_sequence': 0}, InvalidInput),
                               ({'through_sequence': 2}, InvalidInput), ({'generation': True}, InvalidInput)):
            with self.subTest(changes=changes), self.assertRaises(error):
                self.resume(cursor=replace(cursor, **changes))
        with self.assertRaises(InvalidInput):
            self.resume(cursor={})
        self.foreign()
        with self.assertRaises(CheckpointMissing):
            self.store.resume('beta', 'early', 'rev1')

    def test_fingerprint_and_superseded_or_provisional_reference_are_stale(self):
        self.checkpoint()
        with self.assertRaises(StaleCheckpoint):
            self.store.resume('alpha', 'early', 'rev2')
        self.store._connection.execute("UPDATE records SET state='provisional' WHERE record_id='one'")
        with self.assertRaises(StaleCheckpoint):
            self.resume()
        self.store._connection.execute("UPDATE records SET state='active', repository_fingerprint='rev2' WHERE record_id='one'")
        with self.assertRaises(StaleCheckpoint):
            self.resume()
        self.store._connection.execute("UPDATE records SET repository_fingerprint=NULL WHERE record_id='one'")
        self.store.put_records('alpha', [self.item('new', supersedes='one')])
        with self.assertRaises(StaleCheckpoint):
            self.resume()
        self.assertEqual(self.checkpoint(), self.checkpoint())  # Historical retry remains explicit.

    def test_corrupt_latest_no_fallback_and_unsupported_format(self):
        self.checkpoint()
        cp = self.checkpoint('cp2', expected_generation=1)
        for field, value, original in (('state_json', '{}', cp.state_json),
                                        ('state_json', '{', cp.state_json),
                                        ('payload_hash', '0' * 64, cp.payload_hash),
                                        ('record_count', 0, 1)):
            with self.subTest(field=field, value=value):
                self.store._connection.execute(f'UPDATE checkpoints SET {field}=? WHERE checkpoint_id=?', (value, 'cp2'))
                with self.assertRaises(StorageCorrupt):
                    self.resume()
                self.store._connection.execute(f'UPDATE checkpoints SET {field}=? WHERE checkpoint_id=?', (original, 'cp2'))
        self.store._connection.execute("UPDATE checkpoints SET format_version=2 WHERE checkpoint_id='cp2'")
        with self.assertRaises(SchemaIncompatible):
            self.resume()
        with self.assertRaises(SchemaIncompatible):
            self.store.check_integrity()

    def test_missing_reference_rows_and_missing_records_fail_closed(self):
        self.checkpoint()
        self.store._connection.execute('DELETE FROM checkpoint_records')
        with self.assertRaises(StorageCorrupt):
            self.resume()
        self.store._connection.execute("INSERT INTO checkpoint_records VALUES ('alpha','early','cp1','one')")
        self.store._connection.execute('PRAGMA foreign_keys=OFF')
        self.store._connection.execute('DELETE FROM record_sources')
        self.store._connection.execute('DELETE FROM records')
        with self.assertRaises(StorageCorrupt):
            self.resume()

    def test_boundary_payload_integrity_and_replay_gaps(self):
        self.checkpoint()
        self.store._connection.execute("UPDATE events SET payload='altered' WHERE sequence=1")
        with self.assertRaises(StorageCorrupt):
            self.resume()
        self.store._connection.execute('UPDATE events SET payload=? WHERE sequence=1', (self.event.payload,))
        self.store.append_events('alpha', 'early', [EventInput('n2', 'note', 'two'), EventInput('n3', 'note', 'three')])
        self.store._connection.execute('DELETE FROM events WHERE sequence=2')
        with self.assertRaises(StorageCorrupt):
            self.resume()

    def test_consistent_resume_snapshot_with_intervening_writer(self):
        cp = self.checkpoint()
        self.store.append_events('alpha', 'early', [EventInput('n2', 'note', 'two')])
        with CheckpointStore(self.path) as writer:
            selected = self.store._selected
            def interleave(*args, **kwargs):
                writer.put_records('alpha', [self.item('new', supersedes='one')])
                writer.append_events('alpha', 'early', [EventInput('n3', 'note', 'three')])
                return selected(*args, **kwargs)
            with patch.object(self.store, '_selected', side_effect=interleave):
                result = self.resume()
        self.assertEqual(result.checkpoint, cp)
        self.assertEqual([e.sequence for e in result.events], [2])
        self.assertEqual(result.records[0].state, 'active')
        with self.assertRaises(StaleCheckpoint):
            self.resume()

    def test_partial_writes_io_full_commit_and_interrupt_preserve_previous(self):
        original = self.checkpoint()
        self.store.close()
        for prefix in ('INSERT INTO checkpoints', 'INSERT INTO checkpoint_records', 'COMMIT'):
            for fault in (sqlite_fault(sqlite3.SQLITE_IOERR), sqlite_fault(sqlite3.SQLITE_FULL), KeyboardInterrupt()):
                with self.subTest(prefix=prefix, fault=type(fault)):
                    with fault_connections(), CheckpointStore(self.path) as store:
                        store._connection.failure_prefix = prefix
                        store._connection.fault = fault
                        with self.assertRaises(KeyboardInterrupt if isinstance(fault, KeyboardInterrupt) else StorageFailure):
                            store.checkpoint('alpha', 'early', 'cp2', expected_generation=1, expected_last_sequence=1,
                                             record_ids=['one'], pending_steps=[], caller_state={}, repository_fingerprint='rev1')
                        self.assertFalse(store._connection.in_transaction)
                        self.assertEqual(store.resume('alpha', 'early', 'rev1').checkpoint, original)
                        self.assertEqual(store._connection.execute('SELECT COUNT(*) FROM checkpoints').fetchone(), (1,))
                        self.assertEqual(store._connection.execute('SELECT COUNT(*) FROM checkpoint_records').fetchone(), (1,))

    def test_busy_and_read_failure_preserve_previous(self):
        original = self.checkpoint()
        self.store.close()
        with fault_connections(), CheckpointStore(self.path, config=RecordConfig(busy_timeout_ms=0)) as store:
            writer = CONNECT(self.path, isolation_level=None)
            try:
                writer.execute('BEGIN IMMEDIATE')
                with self.assertRaises(StorageBusy):
                    store.checkpoint('alpha', 'early', 'cp2', expected_generation=1, expected_last_sequence=1,
                                     record_ids=[], pending_steps=[], caller_state={}, repository_fingerprint='rev1')
            finally:
                writer.execute('ROLLBACK'); writer.close()
            store._connection.failure_prefix = 'SELECT * FROM checkpoints'
            store._connection.fault = sqlite_fault(sqlite3.SQLITE_IOERR)
            with self.assertRaises(StorageFailure):
                store.resume('alpha', 'early', 'rev1')
            self.assertFalse(store._connection.in_transaction)
            self.assertEqual(store.resume('alpha', 'early', 'rev1').checkpoint, original)

    def test_checkpoint_serializes_against_event_writer(self):
        with CheckpointStore(self.path, config=RecordConfig(busy_timeout_ms=0)) as writer:
            selected = self.store._selected
            def competing_append(*args, **kwargs):
                with self.assertRaises(StorageBusy):
                    writer.append_events('alpha', 'early', [EventInput('later', 'note', 'after boundary')])
                return selected(*args, **kwargs)
            with patch.object(self.store, '_selected', side_effect=competing_append):
                cp = self.checkpoint()
            later = writer.append_events('alpha', 'early', [EventInput('later', 'note', 'after boundary')]).events
        self.assertEqual(cp.last_sequence, 1)
        self.assertEqual(self.resume().events, later)

    def test_failed_rollback_closes_connection_and_reopen_keeps_previous(self):
        original = self.checkpoint()
        self.store.close()
        with fault_connections(), CheckpointStore(self.path) as store:
            store._connection.failure_prefix = 'INSERT INTO checkpoint_records'
            store._connection.fault = sqlite_fault(sqlite3.SQLITE_IOERR)
            store._connection.fail_rollback = True
            with self.assertRaises(StorageFailure):
                store.checkpoint('alpha', 'early', 'cp2', expected_generation=1, expected_last_sequence=1,
                                 record_ids=['one'], pending_steps=[], caller_state={}, repository_fingerprint='rev1')
            with self.assertRaises(sqlite3.ProgrammingError):
                store._connection.execute('SELECT 1')
        with CheckpointStore(self.path) as store:
            self.assertEqual(store.resume('alpha', 'early', 'rev1').checkpoint, original)
