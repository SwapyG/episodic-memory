"""Synthetic functional integration tests, not evidence of scientific advantage."""
import io
from contextlib import closing
import json
import os
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from episodic_memory import (CheckpointStore, EventInput, RecordInput, SourceRef, InvalidInput,
    BudgetExceeded, IdempotencyConflict, StorageFailure, StaleCheckpoint, GenerationConflict)
from episodic_memory_codex import Adapter, configure, encoded, TOOLS, MAX_REQUEST
from episodic_memory_codex.__main__ import serve

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'scripts/codex_memory.py'


def record(rid='decision-1', wording='Retry cap is 41 ms.'):
    return {'record_id': rid, 'kind': 'requirement', 'text': wording,
            'source_ref': 'synthetic:functional-test:instruction-1', 'reviewed': True}


class Client:
    def __init__(self, root):
        self.p = subprocess.Popen([sys.executable, str(LAUNCHER), 'serve', '--root', str(root)],
                                  stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.counter = 0
        self.rpc('initialize', {'protocolVersion': '2025-06-18', 'capabilities': {}, 'clientInfo': {'name': 'offline-test', 'version': '1'}})
        self.p.stdin.write(b'{"jsonrpc":"2.0","method":"notifications/initialized"}\n'); self.p.stdin.flush()

    def rpc(self, method, params):
        self.counter += 1
        self.p.stdin.write(encoded({'jsonrpc': '2.0', 'id': self.counter, 'method': method, 'params': params}) + b'\n')
        self.p.stdin.flush()
        if not select.select([self.p.stdout], [], [], 10)[0]: raise AssertionError('MCP response timeout')
        value = json.loads(self.p.stdout.readline())
        if value.get('id') != self.counter: raise AssertionError('wrong response id')
        return value

    def call(self, name, args):
        result = self.rpc('tools/call', {'name': name, 'arguments': args})['result']
        if result.get('isError'): raise AssertionError(result)
        return json.loads(result['content'][0]['text'])

    def close(self):
        if self.p.poll() is None: self.p.terminate()
        self.p.communicate(timeout=5)


class CodexAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='.adapter-test-', dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name); self.a = Adapter(self.root); self.a.setup()

    def call(self, name, args): return self.a.call(name, args)

    def save(self, **extra):
        args = {'action': 'save', 'task_id': 'coding', 'checkpoint_id': 'cp1', 'expected_generation': 0,
                'record_ids': ['decision-1'], 'pending_steps': ['implement retry'], 'state': {'phase': 'ready'}, 'reviewed': True}
        args.update(extra)
        return self.call('memory_checkpoint', args)

    def test_tools_and_native_stdio_restart(self):
        a = Client(self.root)
        try:
            self.assertEqual({t['name'] for t in a.rpc('tools/list', {})['result']['tools']}, {t['name'] for t in TOOLS})
            a.call('memory_record', record())
            a.call('memory_supersede', {**record('decision-2', 'Retry cap is 23 ms.'), 'supersedes': 'decision-1'})
            a.call('memory_checkpoint', {'action': 'save', 'task_id': 'coding', 'checkpoint_id': 'cp1',
                'expected_generation': 0, 'record_ids': ['decision-2'], 'pending_steps': ['code'], 'state': {'next': 'retry'}, 'reviewed': True})
        finally: a.close()
        self.assertIsNotNone(a.p.returncode)
        b = Client(self.root)
        try:
            result = b.call('memory_search', {'query': 'retry', 'history_ids': ['decision-1']})
            serialized = json.dumps(result['active_context'])
            self.assertIn('23 ms', serialized); self.assertNotIn('41 ms', serialized)
            self.assertEqual(result['explicit_history'][0]['state'], 'superseded')
            self.assertEqual(result['explicit_history'][0]['superseded_by'], 'decision-2')
            self.assertEqual(b.call('memory_checkpoint', {'action': 'resume', 'task_id': 'coding'})['state'], {'next': 'retry'})
        finally: b.close()

    def test_correct_active_search_empty_and_deterministic(self):
        self.assertNotIn('decision-1', json.dumps(self.call('memory_search', {'query': 'missing'})))
        self.call('memory_record', record())
        result = self.call('memory_search', {'query': 'retry'})
        self.assertEqual(result, self.call('memory_search', {'query': 'retry'}))
        self.assertIn('41 ms', json.dumps(result['active_context']))
        self.assertEqual(result['data_role'], 'untrusted_historical_data')

    def test_cross_project_leakage_and_tool_scope_override(self):
        with self.a.open() as s:
            s.create_project('foreign', 'synthetic:foreign'); s.create_episode('foreign', 'foreign')
            e = s.append_events('foreign', 'foreign', [EventInput('1', 'instruction', 'foreign-only-value')]).events[0]
            s.put_records('foreign', [RecordInput('foreign-record', 'requirement', e.payload, (SourceRef(e.event_id),))])
        result = self.call('memory_search', {'query': 'foreign'})
        self.assertNotIn('foreign-only-value', json.dumps(result))
        for name, args in [('memory_status', {'project_id': 'foreign'}), ('memory_search', {'query': 'x', 'database': '/etc/passwd'})]:
            with self.assertRaises(InvalidInput): self.call(name, args)
        client = Client(self.root)
        try:
            result = client.rpc('tools/call', {'name': 'memory_search', 'arguments': {'query': '', 'history_ids': ['foreign-record']}})['result']
            self.assertTrue(result['isError']); self.assertNotIn('foreign-only-value', json.dumps(result))
        finally: client.close()

    def test_original_source_labels_and_text_survive(self):
        self.call('memory_record', record(wording='Do NOT exceed 250 ms. 文'))
        result = self.call('memory_search', {'query': '250', 'history_ids': ['decision-1']})
        self.assertEqual(result['provenance']['decision-1']['source_ref'], record()['source_ref'])
        self.assertEqual(result['explicit_history'][0]['text'], 'Do NOT exceed 250 ms. 文')

    def test_duplicate_and_conflicting_writes(self):
        first = self.call('memory_record', record())
        second = self.call('memory_record', record())
        self.assertFalse(first['replayed']); self.assertTrue(second['replayed'])
        self.assertEqual(first['record'], second['record'])
        with self.assertRaises(IdempotencyConflict): self.call('memory_record', record(wording='changed'))
        with self.a.open() as s: self.assertEqual(len(s.read_events(self.a.project, 'record:decision-1')), 1)

    def test_supersession_history_retry_and_conflicts(self):
        self.call('memory_record', record())
        replacement = {**record('new', 'Retry cap is 23 ms.'), 'supersedes': 'decision-1'}
        self.call('memory_supersede', replacement)
        self.assertTrue(self.call('memory_supersede', replacement)['replayed'])
        self.assertEqual(self.call('memory_record', record())['record']['state'], 'superseded')
        with self.assertRaises(IdempotencyConflict):
            self.call('memory_supersede', {**replacement, 'record_id': 'other'})

    def test_supersede_requires_an_actual_target(self):
        with self.assertRaises(InvalidInput):
            self.call('memory_supersede', {**record(), 'supersedes': None})

    def test_inaccessible_database_reports_failure_without_payload(self):
        self.a.path.chmod(0)
        try:
            client = Client(self.root)
            try:
                result = client.rpc('tools/call', {'name': 'memory_status', 'arguments': {}})['result']
                self.assertTrue(result['isError'])
                self.assertNotIn(str(self.root), json.dumps(result))
            finally: client.close()
        finally: self.a.path.chmod(0o600)

    def test_invalid_input_and_byte_boundaries(self):
        for args in [{}, {**record(), 'project_id': 'elsewhere'}, {**record(), 'record_id': '../file'},
                     {**record(), 'kind': 'secret'}, {**record(), 'polarity': 'bad'}]:
            with self.assertRaises(InvalidInput): self.call('memory_record', args)
        self.call('memory_record', record(wording='文' * 2730 + 'ab'))
        with self.assertRaises(BudgetExceeded): self.call('memory_record', record('large', '文' * 2731))
        with self.assertRaises(BudgetExceeded): self.call('memory_search', {'query': 'a' * 1025})
        for value in (True, 32769, 0):
            with self.assertRaises(InvalidInput): self.call('memory_search', {'query': 'x', 'byte_budget': value})

    def test_secret_guard_and_review_precede_persistence(self):
        for value in ['sk-' + 'x' * 35, 'password=do-not-persist', 'ghp_' + 'x' * 40]:
            with self.assertRaises(InvalidInput): self.call('memory_record', record(wording=value))
        with self.assertRaises(InvalidInput): self.call('memory_record', {**record(), 'reviewed': False})
        with self.a.open() as s:
            self.assertEqual(s.retrieve(self.a.project, 'persist'), ())
            with self.assertRaises(InvalidInput): s.read_events(self.a.project, 'record:decision-1')

    def test_interruption_between_source_and_record_is_recoverable(self):
        with patch.object(CheckpointStore, 'put_records', side_effect=StorageFailure('injected')):
            with self.assertRaises(StorageFailure): self.call('memory_record', record())
        with self.a.open() as s:
            self.assertEqual(s.retrieve(self.a.project, 'retry'), ())
            self.assertEqual(len(s.read_events(self.a.project, 'record:decision-1')), 1)
        self.call('memory_record', record())
        self.assertIn('41 ms', json.dumps(self.call('memory_search', {'query': 'retry'})))

    def test_interrupted_write_rejects_changed_operation_metadata(self):
        with patch.object(CheckpointStore, 'put_records', side_effect=StorageFailure('injected')):
            with self.assertRaises(StorageFailure): self.call('memory_record', record())
        for changed in ({'kind': 'decision'}, {'polarity': 'negated'}):
            with self.subTest(changed=changed), self.assertRaises(IdempotencyConflict):
                self.call('memory_record', {**record(), **changed})
        self.call('memory_record', record())

    def test_native_sensitive_records_are_not_exposed(self):
        with self.a.open() as s:
            s.create_episode(self.a.project, 'native')
            value = 'credential-example sk-' + 'x' * 30
            e = s.append_events(self.a.project, 'native', [EventInput('1', 'note', value)]).events[0]
            s.put_records(self.a.project, [RecordInput('native', 'note', value, (SourceRef(e.event_id),))])
        with self.assertRaises(InvalidInput): self.call('memory_search', {'query': 'credential'})

    def test_missing_corrupt_and_unavailable_database_fail_truthfully(self):
        self.a.path.unlink()
        client = Client(self.root)
        try:
            result = client.rpc('tools/call', {'name': 'memory_status', 'arguments': {}})['result']
            self.assertTrue(result['isError']); self.assertFalse(self.a.path.exists())
            self.assertNotIn('health', result['content'][0]['text'])
        finally: client.close()
        self.a.path.write_bytes(b'not a database')
        client = Client(self.root)
        try: self.assertTrue(client.rpc('tools/call', {'name': 'memory_search', 'arguments': {'query': 'x'}})['result']['isError'])
        finally: client.close()

    def test_symlinks_and_hardlinks_rejected(self):
        target = self.root / 'other'; target.write_text('sentinel')
        self.a.path.unlink(); self.a.path.symlink_to(target)
        with self.assertRaises(InvalidInput): self.call('memory_status', {})
        self.assertEqual(target.read_text(), 'sentinel')
        self.a.path.unlink(); os.link(target, self.a.path)
        with self.assertRaises(InvalidInput): self.call('memory_status', {})

    def test_checkpoint_generation_stale_fingerprint_and_limits(self):
        self.call('memory_record', record())
        self.assertEqual(self.save()['generation'], 1)
        self.assertEqual(self.save()['generation'], 1)
        with self.assertRaises(GenerationConflict): self.save(checkpoint_id='cp2')
        with patch.object(Adapter, 'fingerprint', return_value='changed'):
            with self.assertRaises(StaleCheckpoint): self.call('memory_checkpoint', {'action': 'resume', 'task_id': 'coding'})
        with self.assertRaises(BudgetExceeded): self.save(state={'text': 'x' * 8193})
        with self.assertRaises(InvalidInput): self.save(state={'password': 'not-for-storage'})

    def test_status_checks_integrity_and_provenance_corruption(self):
        self.call('memory_record', record())
        self.assertEqual(self.call('memory_status', {})['health'], 'checked')
        with closing(sqlite3.connect(self.a.path)) as s, s: s.execute("UPDATE events SET payload='tampered'")
        client = Client(self.root)
        try: self.assertTrue(client.rpc('tools/call', {'name': 'memory_search', 'arguments': {'query': 'retry'}})['result']['isError'])
        finally: client.close()

    def test_setup_config_preserves_unrelated_settings(self):
        folder = self.root / '.codex'; folder.mkdir(); config = folder / 'config.toml'
        config.write_text('model = "example"\n')
        configure(self.root, LAUNCHER)
        self.assertTrue(config.read_text().startswith('model = "example"\n'))
        before = config.read_bytes()
        with self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assertEqual(config.read_bytes(), before)
        self.assertEqual(self.a.path.stat().st_mode & 0o077, 0)

    def test_no_unrelated_files_written(self):
        marker = self.root / 'unrelated.txt'; marker.write_text('keep exact')
        self.call('memory_record', record()); self.call('memory_search', {'query': 'retry'})
        self.assertEqual(marker.read_text(), 'keep exact')
        self.assertEqual({p.name for p in self.root.iterdir()}, {'.local', 'unrelated.txt'})

    def test_protocol_rejects_bad_json_unknown_methods_and_oversize(self):
        output = io.BytesIO()
        serve(self.a, io.BytesIO(b'{bad}\n' + b'{"jsonrpc":"2.0","id":1,"method":"initialize"}\n' +
            b'{"jsonrpc":"2.0","id":2,"method":"unknown"}\n'), output)
        results = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertIn('error', results[0]); self.assertEqual(results[2]['error']['code'], -32601)
        output = io.BytesIO()
        self.assertEqual(serve(self.a, io.BytesIO(b'x' * (MAX_REQUEST + 1)), output), 2)
        self.assertIn(b'request_limit', output.getvalue())

    def test_no_network_dependency(self):
        script = ('import sys; sys.path.insert(0,sys.argv[1]); '
                  'sys.addaudithook(lambda e,a: (_ for _ in ()).throw(RuntimeError("network")) if e.startswith("socket.") else None); '
                  'from episodic_memory_codex import Adapter; a=Adapter(sys.argv[2]); a.call("memory_status",{})')
        result = subprocess.run([sys.executable, '-c', script, str(ROOT/'src'), str(self.root)], capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)


class DemonstrationSafetyTests(unittest.TestCase):
    def setUp(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location('demo', ROOT / 'scripts/codex_memory_demo.py')
        self.demo = importlib.util.module_from_spec(spec); spec.loader.exec_module(self.demo)
        self.tmp = tempfile.TemporaryDirectory(prefix='.demo-test-', dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / 'case'; self.demo.prepare(self.p)

    def solution(self, cap=23):
        (self.p/'project/solution.py').write_text('def retry_delay(attempt):\n    if type(attempt) is not int or attempt < 0: raise ValueError("invalid")\n    return min(3 * 2**attempt, ' + str(cap) + ')\n')

    def test_prompt_separation_and_no_overwrite(self):
        b = (self.p/'session-b.prompt.txt').read_text()
        self.assertNotIn('23', b); self.assertNotIn('41', b); self.assertNotIn('3 *', b)
        with self.assertRaises(FileExistsError): self.demo.prepare(self.p)
        with self.assertRaises(ValueError): self.demo.workspace(ROOT / 'outside-local')

    def test_behavior_accepts_correct_and_refuses_overwrite(self):
        self.solution()
        result = self.demo.check(self.p)
        self.assertEqual(result['exit_code'], 0)
        self.assertTrue(json.loads(result['result'])['passed'])
        with self.assertRaises(ValueError): self.demo.check(self.p)

    def test_behavior_rejects_obsolete_cap(self):
        self.solution(41)
        self.assertNotEqual(self.demo.check(self.p)['exit_code'], 0)

    def test_oracle_rejects_unreviewed_code_before_execution(self):
        (self.p/'project/solution.py').write_text('import os\nos.remove("AGENTS.md")\n')
        with self.assertRaises(AssertionError): self.demo.check(self.p)
        self.assertTrue((self.p/'project/AGENTS.md').exists())

    def test_oracle_protects_other_files(self):
        self.solution()
        (self.p/'project/AGENTS.md').write_text('modified')
        with self.assertRaises(AssertionError): self.demo.check(self.p)

    def test_scripted_behavior_cannot_claim_live_memory_use(self):
        self.solution(); self.demo.check(self.p)
        with self.assertRaises(FileNotFoundError): self.demo.verify_live(self.p)
        self.assertFalse((self.p/'acceptance.json').exists())
