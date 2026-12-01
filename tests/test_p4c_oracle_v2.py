"""Controller-only synthetic tests; no target repair or live model sessions."""
import importlib.util
from pathlib import Path
import sys
import tempfile
import time
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('p4c_oracle_v2', ROOT / 'scripts/p4c_oracle_v2.py')
oracle = importlib.util.module_from_spec(spec)
spec.loader.exec_module(oracle)


def result(stdout=b'', **changes):
    return {'status': 'complete', 'returncode': 0, 'stdout': stdout, 'stderr': b'', **changes}



class OracleV2Tests(unittest.TestCase):
    def valid_wire(self, rid, after=9000):
        return b''.join(oracle.line(v) for v in [
            {'jsonrpc': '2.0', 'id': 1, 'result': {}},
            {'jsonrpc': '2.0', 'id': rid, 'result': {}},
            {'jsonrpc': '2.0', 'id': after, 'result': {}}])

    def test_all_valid_ids_preserved(self):
        for _, rid in oracle.VALID:
            with self.subTest(rid=rid):
                self.assertTrue(oracle.evaluate(result(self.valid_wire(rid)), 'valid', rid))

    def test_false_cannot_replace_zero(self):
        self.assertFalse(oracle.evaluate(result(self.valid_wire(False)), 'valid', 0))

    def test_float_cannot_replace_integer(self):
        self.assertFalse(oracle.evaluate(result(self.valid_wire(7.0)), 'valid', 7))

    def test_float_cannot_replace_followup_integer(self):
        self.assertFalse(oracle.evaluate(result(self.valid_wire(7, 9000.0)), 'valid', 7))

    def test_float_error_code_rejected(self):
        self.assertFalse(oracle.error({'jsonrpc': '2.0', 'id': None,
                                       'error': {'code': -32600.0, 'message': 'invalid_request'}}))
        self.assertTrue(oracle.error({'jsonrpc': '2.0', 'id': None,
                                      'error': {'code': -32600, 'message': 'invalid_request'}}))

    def test_duplicate_response_keys_and_nonfinite_rejected(self):
        for raw in [b'{"id":3,"id":0}', b'{"x":{"a":1,"a":1}}', b'NaN', b'Infinity']:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                oracle.decode(raw)
        raw = self.valid_wire(0).replace(b'"id":0', b'"id":7,"id":0')
        self.assertFalse(oracle.evaluate(result(raw), 'valid', 0))

    def test_malformed_output_and_failures_fail_closed(self):
        for raw in [b'', b'not-json', b'\xff', b'[]', b'null', b'{}', b'{}\n{}\n{}']:
            self.assertFalse(oracle.evaluate(result(raw), 'valid', 7))
            self.assertFalse(oracle.evaluate(result(raw), 'spy'))
        for change in [{'status': 'timeout'}, {'status': 'output_limit'}, {'returncode': 1}, {'stderr': b'error'}]:
            self.assertFalse(oracle.evaluate(result(self.valid_wire(7), **change), 'valid', 7))

    def test_exact_nested_types_and_extra_fields(self):
        self.assertFalse(oracle.exact({'v': [False]}, {'v': [0]}))
        self.assertFalse(oracle.exact({'v': 1, 'extra': None}, {'v': 1}))
        self.assertFalse(oracle.exact({'v': None}, {'v': ''}))

    def test_spy_rejects_dispatch_and_mistyped_metadata(self):
        values = [{'id': 1, 'result': {}}, {'jsonrpc': '2.0', 'id': None,
                  'error': {'code': -32600, 'message': 'invalid_request'}},
                  {'jsonrpc': '2.0', 'id': 9000, 'result': {}}]
        data = {'status': 0, 'calls': 0, 'failure': None,
                'wire': b''.join(oracle.line(v) for v in values).hex()}
        self.assertTrue(oracle.evaluate(result(oracle.line(data)), 'spy'))
        for changes in [{'calls': 1}, {'calls': False}, {'status': 0.0}, {'wire': 'XX'}, {'failure': 'candidate_exception'}]:
            self.assertFalse(oracle.evaluate(result(oracle.line(data | changes)), 'spy'))

    def test_original_case_names_order_and_requests_preserved(self):
        expected = (['wire-' + n for n in ['positive','zero','negative','null','empty','bmp','astral','long',
                                          'high','low','embedded','bool','float','array','object']]
                    + ['no-dispatch-' + n for n in ['high','low','embedded','bool','float','array','object']]
                    + ['bad-json','bad-utf8','oversize','unknown-method','notification'])
        cases = list(oracle.cases())
        self.assertEqual([r[0] for r in cases], expected)
        self.assertEqual(len(cases), 27)
        self.assertEqual(len(cases[24][3]), 131073)
        self.assertEqual(cases[0][3].count(b'\n'), 3)

    def test_constants_require_integer_exact_values(self):
        self.assertTrue(oracle.evaluate(result(b'{"request":131072,"response":131072}'), 'constants'))
        self.assertFalse(oracle.evaluate(result(b'{"request":131072.0,"response":131072}'), 'constants'))

    def test_sandbox_profile_has_no_unsandboxed_fallback(self):
        command = oracle.sandbox_command('/synthetic/codex', '/synthetic/scratch', ['python', 'fixture'])
        self.assertEqual(command[:4], ['/synthetic/codex', 'sandbox', '-P', 'p4c_oracle_v2'])
        self.assertIn('network={enabled=false}', command[5])
        self.assertIn('"/"="read"', command[5])
        self.assertIn('"/synthetic/scratch"="write"', command[5])

    def invoke(self, code, raw=b'', **limits):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            return oracle.bounded_run([sys.executable, '-I', '-B', '-c', code], raw,
                                      cwd=directory, **limits)

    def test_complete_process_and_large_stdin(self):
        data = b'x' * 131073
        got = self.invoke('import sys;sys.stdout.buffer.write(sys.stdin.buffer.read())', data)
        self.assertEqual(got, result(data))

    def test_stdout_and_stderr_are_independently_bounded(self):
        for fd in [1, 2]:
            with self.subTest(fd=fd):
                got = self.invoke(f'import os\nwhile True: os.write({fd}, b"x"*8192)', cap=4096)
                self.assertEqual(got['status'], 'output_limit')
                self.assertLessEqual(len(got['stdout']), 4096)
                self.assertLessEqual(len(got['stderr']), 4096)

    def test_exact_output_boundary_and_one_byte_over(self):
        self.assertEqual(self.invoke('print("x"*31)', cap=32)['status'], 'complete')
        self.assertEqual(self.invoke('print("x"*32)', cap=32)['status'], 'output_limit')

    def test_timeout_cleans_up_child_in_same_process_group(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as directory:
            sentinel = Path(directory) / 'sentinel'
            child = 'import time,pathlib,sys;time.sleep(.7);pathlib.Path(sys.argv[1]).write_text("leak")'
            parent = 'import subprocess,sys,time;subprocess.Popen([sys.executable,"-c",sys.argv[1],sys.argv[2]]);time.sleep(5)'
            got = oracle.bounded_run([sys.executable, '-I', '-B', '-c', parent, child, str(sentinel)],
                                     cwd=directory, timeout=.2)
            self.assertEqual(got['status'], 'timeout')
            self.assertEqual(got['returncode'], -9)
            time.sleep(.8)
            self.assertFalse(sentinel.exists())

    def test_exited_parent_does_not_leave_child_holding_pipes(self):
        got = self.invoke('import subprocess,sys;subprocess.Popen([sys.executable,"-c","import time;time.sleep(5)"])', timeout=.2)
        self.assertEqual(got['status'], 'timeout')

    def test_invalid_limits_and_launch_failure(self):
        for args in [{'timeout': 0}, {'cap': 0}]:
            with self.assertRaises(ValueError):
                self.invoke('pass', **args)
        got = oracle.bounded_run(['/nonexistent-p4c-test-command'], cwd=ROOT)
        self.assertEqual(got['status'], 'launch_failure')


if __name__ == '__main__':
    unittest.main()
