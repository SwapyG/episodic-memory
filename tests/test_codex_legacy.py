"""Public-interface regression coverage for historical adapter state classification."""
from contextlib import closing
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from episodic_memory import (BudgetExceeded, CheckpointStore, GenerationConflict, InvalidInput,
    SchemaIncompatible, StaleCheckpoint, StorageCorrupt, StorageFailure)
from episodic_memory.checkpoint_types import state_json
from episodic_memory_codex import Adapter, encoded
from episodic_memory_codex.compatibility import UNVERIFIED, tracked_state
from test_codex_adapter import Client, record
import test_codex_checkpoint_acceptance as acceptance

ROOT = Path(__file__).resolve().parents[1]
COLLISION = {'adapter_checkpoint_version': 'ordinary user field'}


class LegacyStateTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='.legacy-test-', dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.adapter = Adapter(self.root)
        self.adapter.setup()

    def native(self, state, task='legacy', generation=0, ids=()):
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'task:' + task)
            return store.checkpoint(self.adapter.project, 'task:' + task, 'cp-' + str(generation + 1),
                expected_generation=generation, expected_last_sequence=0, record_ids=ids,
                pending_steps=[], caller_state=state, repository_fingerprint=self.adapter.fingerprint())

    def resume(self, task='legacy'):
        return self.adapter.call('memory_checkpoint', {'action': 'resume', 'task_id': task})

    def arguments(self, **changes):
        args = {'action': 'save', 'task_id': 'legacy', 'checkpoint_id': 'modern',
                'expected_generation': 0, 'record_ids': [], 'pending_steps': [],
                'state': COLLISION, 'reviewed': True}
        args.update(changes)
        return args

    def envelope(self, **changes):
        value = {'adapter_checkpoint_version': 1, 'repository_state': UNVERIFIED,
                 'caller_state_json': encoded(COLLISION).decode()}
        value.update(changes)
        return value

    def test_plain_legacy_exact_round_trip_and_no_rewrite(self):
        original = {'next': 'retry', 'enabled': False, 'value': None, 'numeric': [0, -23, 1.5]}
        saved = self.native(original)
        self.assertEqual(self.resume()['state'], original)
        self.assertFalse(self.resume()['compatibility']['tracked_state_verified'])
        with self.adapter.open() as store:
            self.assertEqual(store.resume(self.adapter.project, 'task:legacy', self.adapter.fingerprint()).checkpoint, saved)

    def test_legacy_string_version_collision_round_trips(self):
        saved = self.native(COLLISION)
        self.assertEqual(saved.caller_state, COLLISION)
        self.assertEqual(self.resume()['state'], COLLISION)

    def test_nested_legacy_values_are_not_recursively_classified(self):
        state = {**COLLISION, 'nested': [{'caller_state_json': '{not an envelope',
                 'repository_state': None, 'adapter_checkpoint_version': 99}, ['文', False, None, -250]]}
        self.native(state)
        self.assertEqual(self.resume()['state'], state)

    def test_existing_v1_envelope_returns_caller_not_wrapper(self):
        saved = self.native(self.envelope())
        self.assertEqual(self.resume()['state'], COLLISION)
        self.assertEqual(self.resume()['checkpoint']['payload_hash'], saved.payload_hash)

    def test_identifiable_malformed_envelopes_are_rejected(self):
        envelope = self.envelope()
        malformed = [dict(envelope, extra='unexpected'),
                     self.envelope(repository_state=None), self.envelope(caller_state_json={}),
                     {'repository_state': UNVERIFIED}, {'caller_state_json': '{}'}]
        malformed += [{k: v for k, v in envelope.items() if k != removed} for removed in envelope]
        for i, value in enumerate(malformed):
            with self.subTest(case=i):
                task = 'malformed-' + str(i)
                self.native(value, task)
                with self.assertRaises(SchemaIncompatible): self.resume(task)

    def test_unsupported_versions_and_nonstring_marker_only_fail_closed(self):
        for i, version in enumerate((0, 2, 99, True, 1.0, None, [], {}, '99', '1')):
            with self.subTest(version=version):
                task = 'version-' + str(i)
                self.native(self.envelope(adapter_checkpoint_version=version), task)
                with self.assertRaises(SchemaIncompatible): self.resume(task)
                if type(version) is not str:
                    task += '-only'
                    self.native({'adapter_checkpoint_version': version}, task)
                    with self.assertRaises(SchemaIncompatible): self.resume(task)

    def test_ambiguous_string_only_is_legacy_but_structural_keys_are_reserved(self):
        # These bytes cannot reveal whether an unsupported string tag was truncated.
        self.native({'adapter_checkpoint_version': '99'})
        self.assertEqual(self.resume()['state'], {'adapter_checkpoint_version': '99'})
        # Conservative ambiguity: ordinary caller use of structural keys is rejected.
        for i, value in enumerate(({'repository_state': 'caller value'},
                                   {**COLLISION, 'caller_state_json': 'caller value'})):
            task = 'reserved-' + str(i)
            self.native(value, task)
            with self.assertRaises(SchemaIncompatible): self.resume(task)

    def test_invalid_inner_json_and_bounds_still_rejected(self):
        deep = '{}'
        for _ in range(17): deep = '{"n":' + deep + '}'
        for i, value in enumerate(('{truncated', 'null', '[]', '"scalar"',
                                    '{"n":NaN}', '{"n":9223372036854775808}',
                                    'x' * 8193, deep, '{"n":[' + ','.join('0' for _ in range(4096)) + ']}')):
            task = 'inner-' + str(i)
            self.native(self.envelope(caller_state_json=value), task)
            with self.assertRaises(SchemaIncompatible): self.resume(task)

    def test_generation_conflict_and_legacy_to_modern_append(self):
        original = self.native(COLLISION)
        with self.assertRaises(GenerationConflict):
            self.adapter.call('memory_checkpoint', self.arguments())
        self.assertEqual(self.resume()['state'], COLLISION)
        args = self.arguments(expected_generation=1)
        saved = self.adapter.call('memory_checkpoint', args)
        self.assertEqual(saved['generation'], 2)
        self.assertEqual(self.adapter.call('memory_checkpoint', args), saved)
        self.assertEqual(self.resume()['checkpoint']['generation'], 2)
        with self.adapter.open() as store:
            old = store.checkpoint(self.adapter.project, 'task:legacy', 'cp-1',
                expected_generation=0, expected_last_sequence=0, record_ids=[], pending_steps=[],
                caller_state=COLLISION, repository_fingerprint=self.adapter.fingerprint())
        self.assertEqual(old, original)

    def test_superseded_references_rejected_for_legacy_and_modern(self):
        self.adapter.call('memory_record', record())
        self.native(COLLISION, ids=['decision-1'])
        self.adapter.call('memory_checkpoint', self.arguments(task_id='modern', record_ids=['decision-1']))
        self.adapter.call('memory_supersede', {**record('new', 'Use 23 ms.'), 'supersedes': 'decision-1'})
        for task in ('legacy', 'modern'):
            with self.assertRaises(StaleCheckpoint): self.resume(task)

    def test_core_integrity_detects_truncation_without_fallback(self):
        self.native({'old': True})
        self.native(self.envelope(), generation=1)
        with closing(sqlite3.connect(self.adapter.path)) as db, db:
            db.execute('UPDATE checkpoints SET state_json=? WHERE generation=?',
                       (state_json([], COLLISION), 2))  # Valid JSON, deliberately wrong digest.
        with self.assertRaises(StorageCorrupt): self.resume()

    def test_state_byte_depth_node_and_value_limits(self):
        # Legacy core supports more than the adapter's newer 8 KiB save ceiling.
        legacy = {**COLLISION, 'text': '文' * 4000}
        self.native(legacy)
        self.assertEqual(self.resume()['state'], legacy)
        deep = {}
        for _ in range(17): deep = {'nested': deep}
        for state in ({'text': 'x' * 65536}, {'nodes': [0] * 4096}, deep):
            with self.subTest(state_kind=next(iter(state))):
                with self.assertRaises(BudgetExceeded): self.native(state, task='invalid')
        for state in ({'n': 2**80}, {'n': float('nan')}):
            with self.assertRaises(InvalidInput): self.native(state, task='invalid')
        exact = {'s': 'x' * (8192 - len(encoded({'s': ''})) - len(encoded([])))}
        self.adapter.call('memory_checkpoint', self.arguments(task_id='boundary', state=exact))
        self.assertEqual(self.resume('boundary')['state'], exact)
        with self.assertRaises(BudgetExceeded):
            self.adapter.call('memory_checkpoint', self.arguments(task_id='too-big', state={'s': exact['s'] + 'x'}))
        for state in ({'nodes': [0] * 4096}, deep):
            with self.assertRaises(BudgetExceeded):
                self.adapter.call('memory_checkpoint', self.arguments(task_id='invalid-save', state=state))

    def test_core_writer_and_fresh_stdio_resume_legacy(self):
        # Trusted fixed local script uses the original public persistence API.
        code = '''
import sys
from episodic_memory_codex import Adapter
a = Adapter(sys.argv[1])
with a.open() as s:
    s.create_episode(a.project, 'task:legacy')
    s.checkpoint(a.project, 'task:legacy', 'old', expected_generation=0,
        expected_last_sequence=0, record_ids=[], pending_steps=[],
        caller_state={'adapter_checkpoint_version': 'ordinary user field'},
        repository_fingerprint=a.fingerprint())
'''
        result = subprocess.run([sys.executable, '-c', code, str(self.root)], capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        client = Client(self.root)
        try:
            resumed = client.call('memory_checkpoint', {'action': 'resume', 'task_id': 'legacy'})
            self.assertEqual(resumed['state'], COLLISION)
        finally: client.close()

    def test_modern_save_and_resume_in_distinct_stdio_processes(self):
        a = Client(self.root)
        try: saved = a.call('memory_checkpoint', self.arguments())
        finally: a.close()
        b = Client(self.root)
        try:
            self.assertNotEqual(a.p.pid, b.p.pid)
            self.assertIsNotNone(a.p.returncode)
            result = b.call('memory_checkpoint', {'action': 'resume', 'task_id': 'legacy'})
            self.assertEqual(result['state'], COLLISION)
            self.assertEqual(result['checkpoint']['generation'], saved['generation'])
        finally: b.close()

    def test_failed_append_preserves_previous_generation(self):
        saved = self.native(COLLISION)
        original = CheckpointStore.checkpoint
        def denied_insert(store, *args, **kwargs):
            def authorize(action, table, column, database, trigger):
                return sqlite3.SQLITE_DENY if action == sqlite3.SQLITE_INSERT and table == 'checkpoints' else sqlite3.SQLITE_OK
            store._connection.set_authorizer(authorize)
            try: return original(store, *args, **kwargs)
            finally: store._connection.set_authorizer(None)
        with patch.object(CheckpointStore, 'checkpoint', denied_insert):
            with self.assertRaises(StorageFailure):
                self.adapter.call('memory_checkpoint', self.arguments(expected_generation=1))
        result = self.resume()
        self.assertEqual(result['state'], COLLISION)
        self.assertEqual(result['checkpoint']['payload_hash'], saved.payload_hash)
        self.assertEqual(result['checkpoint']['generation'], 1)

    def test_read_does_not_modify_foreign_or_other_task_checkpoints(self):
        self.native(COLLISION)
        self.native({'other_task': 'unchanged'}, task='other')
        with self.adapter.open() as store:
            store.create_project('foreign', 'synthetic:foreign')
            store.create_episode('foreign', 'task:legacy')
            store.checkpoint('foreign', 'task:legacy', 'foreign', expected_generation=0,
                expected_last_sequence=0, record_ids=[], pending_steps=[],
                caller_state={'foreign': 'not-returned'}, repository_fingerprint='unborn')
        with closing(sqlite3.connect(self.adapter.path)) as db: before = list(db.iterdump())
        self.assertEqual(self.resume()['state'], COLLISION)
        self.assertEqual(self.resume('other')['state'], {'other_task': 'unchanged'})
        with closing(sqlite3.connect(self.adapter.path)) as db: self.assertEqual(list(db.iterdump()), before)

    def test_cli_error_diagnostic_does_not_include_state(self):
        marker = 'SYNTHETIC_CALLER_CANARY'
        self.native(self.envelope(adapter_checkpoint_version=99, caller_state_json=marker))
        result = subprocess.run([sys.executable, str(ROOT/'scripts/codex_memory.py'), 'call',
            '--root', str(self.root), '--tool', 'memory_checkpoint', '--arguments',
            json.dumps({'action': 'resume', 'task_id': 'legacy'})], capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr.decode().strip(), 'SchemaIncompatible')
        self.assertNotIn(marker, result.stdout.decode() + result.stderr.decode())


class LegacyGitTests(unittest.TestCase):
    setUp = acceptance.CheckpointAcceptance.setUp
    git = acceptance.CheckpointAcceptance.git

    def test_legacy_collision_does_not_bypass_git_verification(self):
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'task:legacy')
            store.checkpoint(self.adapter.project, 'task:legacy', 'old', expected_generation=0,
                expected_last_sequence=0, record_ids=[], pending_steps=[], caller_state=COLLISION,
                repository_fingerprint=self.adapter.fingerprint())
        with self.assertRaises(StaleCheckpoint):
            self.adapter.call('memory_checkpoint', {'action': 'resume', 'task_id': 'legacy'})

    def test_existing_v1_git_envelope_stale_and_restored(self):
        head = self.adapter.fingerprint()
        caller = {**COLLISION, 'repository_state': 'a legitimate wrapped caller field'}
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'task:legacy')
            store.checkpoint(self.adapter.project, 'task:legacy', 'old-v1', expected_generation=0,
                expected_last_sequence=0, record_ids=[], pending_steps=[], caller_state={
                    'adapter_checkpoint_version': 1, 'repository_state': tracked_state(self.root, head),
                    'caller_state_json': encoded(caller).decode()}, repository_fingerprint=head)
        args = {'action': 'resume', 'task_id': 'legacy'}
        self.assertEqual(self.adapter.call('memory_checkpoint', args)['state'], caller)
        original = self.source.read_bytes()
        self.source.write_text('Changed tracked requirement.')
        with self.assertRaises(StaleCheckpoint): self.adapter.call('memory_checkpoint', args)
        self.source.write_bytes(original)
        self.assertTrue(self.adapter.call('memory_checkpoint', args)['compatibility']['tracked_state_verified'])
