"""Synthetic parser/storage fixtures only: never real development evidence."""
from hashlib import sha256
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import episodic_trace as t

SOURCE = sha256(b'synthetic sanitized export for unit testing').hexdigest()


def event(n=1, **changes):
    e = {'id': f'e{n}', 'task': 'task1', 'session': 'session1', 'order': n,
         'observed_at': None, 'kind': 'requirement',
         'source': {'sha256': SOURCE, 'locator': f'lines:{n}-{n}'},
         'content': 'Do not exceed 250 ms. 文', 'references': [], 'supersedes': [],
         'git': {'revision': None, 'dirty': None, 'tree_sha256': None},
         'files_consulted': [], 'documents_available': [],
         'metrics': {'duration_ns': None, 'input_tokens': None, 'output_tokens': None, 'cost': None},
         'outcome': None}
    e.update(changes)
    return e


def batch(events=None, head=None):
    return {'version': t.VERSION, 'trace_id': 'trace1', 'origin': 'synthetic_test',
            'authorization_ref': 'unit-test-only', 'reviewed_redacted': True,
            'sources': [{'sha256': SOURCE, 'redaction': 'reviewed_no_removal'}],
            'expected_head': head, 'events': events or [event()]}


class TraceTests(unittest.TestCase):
    def setUp(self):
        t.LOCAL.mkdir(exist_ok=True)
        self.tmp = tempfile.TemporaryDirectory(prefix='trace-test-', dir=t.LOCAL)
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)
        self.store = self.path / 'trace.db'
        self.source = self.path / 'batch.json'

    def write(self, b):
        self.source.write_bytes(t.encode(b))
        return self.source

    def append(self, b):
        return t.import_batch(self.write(b), self.store)

    def cli(self, *args):
        env = {**os.environ, 'PYTHONPATH': str(t.ROOT / 'src')}
        return subprocess.run([sys.executable, '-m', 'episodic_trace', *map(str, args)],
                              cwd=t.ROOT, env=env, capture_output=True, timeout=10)

    def test_roundtrip_restart_and_exact_original_bytes(self):
        a = self.append(batch())
        b = batch([event(2, session='session2', content='Limit is now 125 ms.', supersedes=['e1'])], a['head'])
        result = self.append(b)
        proc = self.cli('verify', '--store', self.store, '--expected-head', result['head'])
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertEqual(json.loads(proc.stdout), t.verify(self.store))
        with sqlite3.connect(self.store) as conn:
            raw = conn.execute('SELECT body FROM batches WHERE seq=1').fetchone()[0]
        self.assertEqual(json.loads(raw)['events'][0]['content'], 'Do not exceed 250 ms. 文')
        self.assertEqual(result['events'], 2)
        self.assertEqual(result['authenticity'], 'NOT_VERIFIED')
        self.assertEqual(result['missing']['cost'], 2)

    def test_order_duplicates_and_forward_references(self):
        cases = [batch([event(2)]), batch([event(), event(2, id='e1')]),
                 batch([event(references=['e2'])]), batch([event(), event(2, task='other', references=['e1'])])]
        for b in cases:
            with self.subTest(b=b), self.assertRaises(t.TraceError): t.validate(b)

    def test_annotations_cannot_become_original_evidence(self):
        a = event(2, kind='annotation', source=None, references=['e1'], content='Later analyst hypothesis.')
        self.append(batch([event(), a]))
        self.assertEqual(t.verify(self.store)['annotations'], 1)
        for e in [event(3, references=['e2']), event(3, supersedes=['e2']),
                  event(3, kind='annotation', references=['e1'])]:
            with self.assertRaises(t.TraceError): t.validate(batch([event(), a, e]))

    def test_explicit_supersession_does_not_erase_history(self):
        b = batch([event(), event(2, supersedes=['e1'])])
        self.append(b)
        self.assertEqual(t.verify(self.store)['events'], 2)
        b['events'][1]['kind'] = 'tool_call'
        with self.assertRaises(t.TraceError): t.validate(b)

    def test_tool_results_require_call_and_outcomes_are_typed(self):
        t.validate(batch([event(kind='tool_call'), event(2, kind='tool_result', references=['e1']),
                          event(3, kind='test_result', outcome='fail')]))
        for e in [event(kind='tool_result'), event(kind='test_result'), event(outcome='pass')]:
            with self.assertRaises(t.TraceError): t.validate(batch([e]))

    def test_unknowns_and_clock_regressions_not_fabricated(self):
        b = batch([event(observed_at='2026-11-24T02:00:00Z'),
                   event(2, observed_at='2026-11-24T01:00:00Z'), event(3, kind='gap')])
        r = self.append(b)
        self.assertEqual(r['clock_regressions'], 1)
        self.assertEqual(r['missing']['timestamps'], 1)
        self.assertEqual(r['declared_gaps'], 1)
        self.assertEqual(r['completeness'], 'NOT_ESTABLISHED')
        for ts in ['2026-02-30T00:00:00Z', '2026-11-24', '2026-11-24T00:00:00+00:00']:
            with self.assertRaises(t.TraceError): t.validate(batch([event(observed_at=ts)]))

    def test_metrics_unknown_zero_negative_bool_and_currency(self):
        b = batch()
        m = b['events'][0]['metrics']
        m.update(duration_ns=0, input_tokens=0, output_tokens=4, cost={'currency': 'USD', 'amount': '0.001'})
        t.validate(b)
        for val in [-1, True, 1.2, '10', 2**63]:
            m['input_tokens'] = val
            with self.assertRaises(t.TraceError): t.validate(b)
        m['input_tokens'] = None
        for cost in [{'currency': 'usd', 'amount': '1'}, {'currency': 'USD', 'amount': '-1'}, {'currency': 'USD', 'amount': 0}]:
            m['cost'] = cost
            with self.assertRaises(t.TraceError): t.validate(b)

    def test_strict_json_version_and_unexpected_reasoning_field(self):
        for raw in [b'{"a":1,"a":2}', b'{"a":NaN}', b'\xff', b'{', b'[' * 2000]:
            with self.assertRaises(t.TraceError): t.decode(raw)
        for change in [{'version': 'future'}, {'private_reasoning': 'not an observable record'}, {'reviewed_redacted': False}]:
            b = batch(); b.update(change)
            with self.assertRaises(t.TraceError): t.validate(b)
        b = batch(); b['events'][0]['source']['sha256'] = []
        with self.assertRaises(t.TraceError): t.validate(b)

    def test_source_authorization_redaction_and_privacy_guards(self):
        for mutate in [lambda b: b.update(authorization_ref=''),
                       lambda b: b['events'][0]['source'].update(sha256='a' * 64),
                       lambda b: b['events'][0]['source'].update(locator='lines:2-1'),
                       lambda b: b['events'][0].update(content='ghp_' + 'x' * 40)]:
            b = batch(); mutate(b)
            with self.assertRaises(t.TraceError) as caught: self.append(b)
            self.assertNotIn('xxxxx', str(caught.exception))
        b = batch(); b['reviewed_redacted'] = False
        absent = self.path / 'uncreated.db'
        with self.assertRaises(t.TraceError): t.import_batch(self.write(b), absent)
        self.assertFalse(absent.exists())

    def test_file_visibility_is_not_access_and_paths_reject_escape(self):
        b = batch(); b['events'][0]['documents_available'] = [{'path': 'docs/not-read.md', 'sha256': None}]
        b['events'][0]['files_consulted'] = [{'path': 'src/not-present.py', 'sha256': SOURCE}]
        t.validate(b)  # Deliberately does not open these files or assert they existed.
        for p in ['../private', '/etc/passwd', '.env', '.git/config', 'a//b', 'a\\b', '.local/session']:
            b['events'][0]['files_consulted'][0]['path'] = p
            with self.assertRaises(t.TraceError): t.validate(b)

    def test_unicode_and_exact_content_limit(self):
        t.validate(batch([event(content='文' * (32768 // 3) + 'ab')]))
        with self.assertRaises(t.TraceError): t.validate(batch([event(content='文' * (32768 // 3) + 'abc')]))
        b = batch(); b['events'][0]['content'] = '\ud800'
        with self.assertRaises(t.TraceError): t.validate(b)

    def test_batch_event_and_byte_limits(self):
        t.validate(batch([event(i) for i in range(1, 101)]))
        with self.assertRaises(t.TraceError): t.validate(batch([event(i) for i in range(1, 102)]))
        raw = b'{}' + b' ' * (t.MAX_BATCH_BYTES - 2)
        self.assertEqual(t.decode(raw), {})
        with self.assertRaises(t.TraceError): t.decode(raw + b' ')
        b = batch([event(content='a' * 32768, files_consulted=[{'path': f'{i}' + 'x' * 500, 'sha256': SOURCE} for i in range(32)],
                         documents_available=[{'path': f'{i}' + 'y' * 500, 'sha256': SOURCE} for i in range(32)])])
        with self.assertRaisesRegex(t.TraceError, 'event_limit'): t.validate(b)

    def test_total_resource_limits_preserve_previous_batch(self):
        a = self.append(batch())
        b = batch([event(2)], a['head'])
        for name, value in [('MAX_BATCHES', 1), ('MAX_TRACE_EVENTS', 1), ('MAX_TRACE_BYTES', len(t.encode(batch())) )]:
            with patch.object(t, name, value), self.assertRaises(t.TraceError): self.append(b)
            self.assertEqual(t.verify(self.store)['head'], a['head'])

    def test_wrong_trace_origin_head_and_duplicate_import(self):
        a = self.append(batch())
        for change in [{'trace_id': 'other'}, {'origin': 'real_export'}, {'expected_head': '0' * 64}]:
            b = batch([event(2)], a['head']); b.update(change)
            with self.assertRaises(t.TraceError): self.append(b)
        with self.assertRaisesRegex(t.TraceError, 'head_conflict'): self.append(batch())
        self.assertEqual(t.verify(self.store)['events'], 1)

    def test_tamper_and_truncation_need_trusted_head(self):
        a = self.append(batch())
        b = self.append(batch([event(2)], a['head']))
        with sqlite3.connect(self.store) as conn:
            conn.execute('DROP TRIGGER no_delete'); conn.execute('DELETE FROM batches WHERE seq=2'); conn.execute(t.SCHEMA['no_delete'])
        self.assertEqual(t.verify(self.store)['head'], a['head'])
        with self.assertRaisesRegex(t.TraceError, 'head_conflict'): t.verify(self.store, b['head'])
        with sqlite3.connect(self.store) as conn:
            conn.execute('DROP TRIGGER no_update'); conn.execute('UPDATE batches SET body=? WHERE seq=1', (b'{}',)); conn.execute(t.SCHEMA['no_update'])
        with self.assertRaisesRegex(t.TraceError, 'integrity_error'): t.verify(self.store)

    def test_schema_and_append_only_constraints(self):
        self.append(batch())
        with sqlite3.connect(self.store) as conn:
            for sql in ['DELETE FROM batches', "UPDATE batches SET hash='x'"]:
                with self.assertRaises(sqlite3.IntegrityError): conn.execute(sql)
            conn.execute('PRAGMA user_version=2')
        with self.assertRaisesRegex(t.TraceError, 'store_schema'): t.verify(self.store)
        self.store.unlink()
        with sqlite3.connect(self.store) as conn: conn.execute('CREATE TABLE sqliteXprivate(x)')
        with self.assertRaisesRegex(t.TraceError, 'store_schema'): self.append(batch())

    def test_partial_insert_and_commit_failure_roll_back(self):
        a = self.append(batch())
        original = t._connect
        for stage in ('insert', 'commit'):
            class Fault:
                def __init__(self, conn): self.conn = conn
                def execute(self, sql, *args):
                    value = self.conn.execute(sql, *args)
                    if stage == 'insert' and sql.startswith('INSERT'): raise sqlite3.OperationalError('private payload')
                    return value
                def commit(self): raise sqlite3.OperationalError('private payload')
                def close(self): self.conn.close()
            with patch.object(t, '_connect', side_effect=lambda *args: Fault(original(*args))):
                with self.assertRaisesRegex(t.TraceError, '^storage_error$'): self.append(batch([event(2)], a['head']))
            self.assertEqual(t.verify(self.store)['head'], a['head'])

    def test_busy_and_concurrent_process_conflict(self):
        a = self.append(batch())
        self.write(batch([event(2)], a['head']))
        lock = sqlite3.connect(self.store, isolation_level=None)
        lock.execute('BEGIN IMMEDIATE')
        try:
            p = self.cli('import', '--input', self.source, '--store', self.store)
            self.assertEqual(p.returncode, 2)
            self.assertEqual(json.loads(p.stderr), {'error': 'store_busy'})
        finally: lock.close()
        env = {**os.environ, 'PYTHONPATH': str(t.ROOT / 'src')}
        commands = [subprocess.Popen([sys.executable, '-m', 'episodic_trace', 'import', '--input', str(self.source), '--store', str(self.store)],
                                    cwd=t.ROOT, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE) for _ in range(2)]
        results = [p.communicate(timeout=10) for p in commands]
        self.assertEqual(sorted(p.returncode for p in commands), [0, 2])
        self.assertIn(b'head_conflict', b''.join(err for _, err in results))
        self.assertEqual(t.verify(self.store)['events'], 2)

    def test_missing_local_path_symlink_hardlink_fifo(self):
        with self.assertRaises(t.TraceError): t.verify(self.store)
        with self.assertRaises(t.TraceError): t.read_batch(t.ROOT / 'README.md')
        self.write(batch())
        link = self.path / 'link'; link.symlink_to(self.source)
        with self.assertRaises(t.TraceError): t.read_batch(link)
        link.unlink(); os.link(self.source, link)
        with self.assertRaises(t.TraceError): t.read_batch(link)
        link.unlink(); os.mkfifo(link)
        with self.assertRaises(t.TraceError): t.read_batch(link)
        self.assertEqual(self.cli('verify', '--store', self.store).returncode, 2)

    def test_cli_never_executes_payload_and_validation_is_read_only(self):
        marker = self.path / 'should-not-exist'
        b = batch([event(kind='tool_call', content=f'touch {marker}')])
        self.write(b)
        proc = self.cli('validate', '--input', self.source)
        self.assertEqual(proc.returncode, 0)
        self.assertFalse(marker.exists()); self.assertFalse(self.store.exists())
        self.assertEqual(self.cli('import', '--input', self.source, '--store', self.store).returncode, 0)
        self.assertFalse(marker.exists())
        self.assertNotIn(str(marker).encode(), proc.stdout + proc.stderr)

    def test_import_network_denied_in_fresh_process(self):
        self.write(batch())
        script = ('import sys; sys.addaudithook(lambda event,args: (_ for _ in ()).throw(RuntimeError("denied")) if event.startswith("socket.") else None); '
                  'from episodic_trace import import_batch,verify; import_batch(sys.argv[1],sys.argv[2]); verify(sys.argv[2])')
        proc = subprocess.run([sys.executable, '-c', script, str(self.source), str(self.store)],
                              cwd=t.ROOT, env={**os.environ, 'PYTHONPATH': str(t.ROOT / 'src')}, capture_output=True, timeout=10)
        self.assertEqual(proc.returncode, 0, proc.stderr)

    def test_malformed_shapes_return_only_trace_errors(self):
        for key in ('trace_id', 'origin', 'authorization_ref', 'sources', 'events'):
            for value in (None, [], {}, True):
                b = batch(); b[key] = value
                with self.subTest(key=key, value=value), self.assertRaises(t.TraceError): t.validate(b)
        for key in ('id', 'order', 'kind', 'source', 'content', 'git', 'metrics', 'references', 'files_consulted'):
            b = batch(); b['events'][0][key] = False
            with self.subTest(key=key), self.assertRaises(t.TraceError): t.validate(b)

    def test_physical_size_corruption_and_private_file_mode(self):
        self.append(batch())
        self.assertEqual(self.store.stat().st_mode & 0o077, 0)
        huge = self.path / 'huge.db'
        with huge.open('wb') as f: f.truncate(t.MAX_STORE_BYTES + 1)
        with self.assertRaisesRegex(t.TraceError, 'store_limit'): t.verify(huge)
        bad = self.path / 'bad.db'; bad.write_bytes(b'private invalid database content')
        with self.assertRaisesRegex(t.TraceError, '^storage_error$'): t.verify(bad)

    def test_broken_chain_even_with_valid_body_hash(self):
        a = self.append(batch()); b = batch([event(2)], a['head']); self.append(b)
        b['expected_head'] = '0' * 64
        raw = t.encode(b)
        with sqlite3.connect(self.store) as conn:
            conn.execute('DROP TRIGGER no_update')
            conn.execute('UPDATE batches SET body=?,hash=? WHERE seq=2', (raw, sha256(raw).hexdigest()))
            conn.execute(t.SCHEMA['no_update'])
        with self.assertRaisesRegex(t.TraceError, 'integrity_error'): t.verify(self.store)


if __name__ == '__main__':
    unittest.main()
