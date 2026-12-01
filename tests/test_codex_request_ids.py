"""Public STDIO request-ID regression tests; synthetic inputs, no model calls."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from episodic_memory_codex import MAX_REQUEST, MAX_RESPONSE
from episodic_memory_codex.__main__ import serve

ROOT = Path(__file__).resolve().parents[1]
INIT = {'jsonrpc': '2.0', 'id': 23, 'method': 'initialize'}
AFTER = {'jsonrpc': '2.0', 'id': -71, 'method': 'ping'}
MARKER = 'SYNTHETIC-PAYLOAD-MUST-NOT-APPEAR'
VALID = [42, 0, -57, None, '', 'ordinary-id', 'café', '🚀', 'q' * 1024, '🚀' * 1024]
INVALID = ['\ud800', '\udfff', 'a\ud800z', False, True, 1.5, 0.0, -0.0, [], {}, [MARKER], {'fixture': MARKER}]


def line(value, *, ascii=True):
    return json.dumps(value, ensure_ascii=ascii, separators=(',', ':')).encode('utf-8') + b'\n'


def request(rid, method='tools/call', **changes):
    value = {'jsonrpc': '2.0', 'id': rid, 'method': method,
             'params': {'name': 'memory_record', 'arguments': {'fixture': MARKER}}}
    return value | changes


class Spy:
    def __init__(self):
        self.calls = []

    def call(self, name, arguments):
        self.calls.append((name, arguments))
        return {'accepted': True}


class RequestIdTests(unittest.TestCase):
    def exchange(self, raw):
        spy, out = Spy(), io.BytesIO()
        status = serve(spy, io.BytesIO(raw), out)
        data = out.getvalue()
        return status, spy, [json.loads(row) for row in data.splitlines()], data

    def assert_id(self, value, expected):
        self.assertIs(type(value), type(expected))
        self.assertEqual(value, expected)

    def assert_error(self, value, rid=None, message='invalid_request'):
        self.assertEqual(set(value), {'jsonrpc', 'id', 'error'})
        self.assert_id(value['id'], rid)
        self.assertIs(type(value['error']['code']), int)
        self.assertEqual(value, {'jsonrpc': '2.0', 'id': rid,
                                 'error': {'code': -32600, 'message': message}})

    def assert_ping(self, value):
        self.assert_id(value['id'], -71)
        self.assertEqual(value, {'jsonrpc': '2.0', 'id': -71, 'result': {}})

    def assert_invalid_id(self, rid):
        status, spy, values, data = self.exchange(line(INIT) + line(request(rid)) + line(AFTER))
        self.assertEqual(status, 0)
        self.assertEqual(spy.calls, [])
        self.assertEqual(len(values), 3)
        self.assert_error(values[1])
        self.assert_ping(values[2])
        self.assertNotIn(MARKER.encode(), data)

    def test_high_surrogate_rejected_before_dispatch(self):
        self.assert_invalid_id('\ud800')

    def test_low_surrogate_rejected_before_dispatch(self):
        self.assert_invalid_id('\udfff')

    def test_embedded_surrogate_rejected_before_dispatch(self):
        self.assert_invalid_id('synthetic\ud800tail')

    def test_booleans_rejected_without_coercion(self):
        for value in [False, True]:
            with self.subTest(value=value):
                self.assert_invalid_id(value)

    def test_floats_rejected_without_coercion(self):
        for value in [1.5, 0.0, -0.0, -27.25]:
            with self.subTest(value=value):
                self.assert_invalid_id(value)

    def test_array_ids_rejected_without_payload_echo(self):
        for value in [[], [MARKER]]:
            with self.subTest(value=value):
                self.assert_invalid_id(value)

    def test_object_ids_rejected_without_payload_echo(self):
        for value in [{}, {'fixture': MARKER}]:
            with self.subTest(value=value):
                self.assert_invalid_id(value)

    def test_valid_ids_preserve_exact_type_and_dispatch(self):
        for rid in VALID:
            with self.subTest(type=type(rid).__name__, size=len(rid) if isinstance(rid, str) else None):
                status, spy, values, _ = self.exchange(line(INIT) + line(request(rid)) + line(AFTER))
                self.assertEqual(status, 0)
                self.assertEqual(spy.calls, [('memory_record', {'fixture': MARKER})])
                self.assertEqual(len(values), 3)
                self.assert_id(values[1]['id'], rid)
                self.assertFalse(values[1]['result']['isError'])
                self.assert_ping(values[2])

    def test_invalid_ids_real_process_recovery(self):
        for rid in INVALID:
            with self.subTest(rid=rid), tempfile.TemporaryDirectory(prefix='.request-id-', dir=ROOT) as directory:
                run = subprocess.run([sys.executable, str(ROOT / 'scripts/codex_memory.py'),
                                      'serve', '--root', directory],
                                     input=line(INIT) + line(request(rid)) + line(AFTER),
                                     capture_output=True, timeout=5)
                self.assertEqual(run.returncode, 0)
                self.assertEqual(run.stderr, b'')
                values = [json.loads(row) for row in run.stdout.splitlines()]
                self.assertEqual(len(values), 3)
                self.assert_error(values[1])
                self.assert_ping(values[2])
                self.assertNotIn(MARKER.encode(), run.stdout + run.stderr)
                self.assertEqual(list(Path(directory).iterdir()), [])

    def test_valid_ids_real_process_roundtrip(self):
        raw = line(INIT) + b''.join(line(request(rid, method='ping', params={})) for rid in VALID) + line(AFTER)
        with tempfile.TemporaryDirectory(prefix='.request-id-', dir=ROOT) as directory:
            run = subprocess.run([sys.executable, str(ROOT / 'scripts/codex_memory.py'), 'serve', '--root', directory],
                                 input=raw, capture_output=True, timeout=5)
            self.assertEqual(run.returncode, 0)
            self.assertEqual(run.stderr, b'')
            values = [json.loads(row) for row in run.stdout.splitlines()]
            self.assertEqual(len(values), len(VALID) + 2)
            for value, rid in zip(values[1:-1], VALID):
                self.assert_id(value['id'], rid)
                self.assertEqual(value, {'jsonrpc': '2.0', 'id': rid, 'result': {}})
            self.assert_ping(values[-1])
            self.assertEqual(list(Path(directory).iterdir()), [])

    def test_escaped_valid_surrogate_pair_remains_valid_unicode(self):
        raw = b'{"jsonrpc":"2.0","id":"\\ud83d\\ude80","method":"ping"}\n'
        status, spy, values, _ = self.exchange(line(INIT) + raw + line(AFTER))
        self.assertEqual(status, 0)
        self.assertEqual(spy.calls, [])
        self.assert_id(values[1]['id'], '🚀')
        self.assert_ping(values[-1])

    def test_invalid_initialize_does_not_initialize_session(self):
        raw = (line(request('\ud800', method='initialize', params={}))
               + line({'jsonrpc': '2.0', 'id': 42, 'method': 'ping'}) + line(INIT) + line(AFTER))
        status, spy, values, _ = self.exchange(raw)
        self.assertEqual(status, 0)
        self.assertEqual(spy.calls, [])
        self.assertEqual(len(values), 4)
        self.assert_error(values[0])
        self.assert_error(values[1], rid=42)
        self.assertIn('result', values[2])
        self.assert_ping(values[3])

    def test_valid_id_is_preserved_for_unrelated_validation_error(self):
        for rid in [0, 'café', None]:
            with self.subTest(rid=rid):
                status, spy, values, _ = self.exchange(line(INIT) + line(request(rid, params=[])) + line(AFTER))
                self.assertEqual(status, 0)
                self.assertEqual(spy.calls, [])
                self.assert_error(values[1], rid=rid)
                self.assert_ping(values[2])

    def test_invalid_id_rejected_for_every_dispatch_route(self):
        for method in ['initialize', 'ping', 'tools/list', 'tools/call', 'unknown', 'notifications/initialized']:
            with self.subTest(method=method):
                status, spy, values, _ = self.exchange(line(INIT) + line(request('\ud800', method=method)) + line(AFTER))
                self.assertEqual(status, 0)
                self.assertEqual(spy.calls, [])
                self.assert_error(values[1])
                self.assert_ping(values[2])

    def test_multiple_errors_and_pings_in_one_session(self):
        raw = line(INIT) + b''.join(line(request(rid)) + line(AFTER) for rid in INVALID)
        status, spy, values, data = self.exchange(raw)
        self.assertEqual(status, 0)
        self.assertEqual(spy.calls, [])
        self.assertEqual(len(values), 1 + 2 * len(INVALID))
        for index in range(len(INVALID)):
            self.assert_error(values[1 + 2 * index])
            self.assert_ping(values[2 + 2 * index])
        self.assertNotIn(MARKER.encode(), data)

    def test_notifications_and_missing_id_contract_unchanged(self):
        raw = (line(INIT) + line({'jsonrpc': '2.0', 'method': 'notifications/initialized'})
               + line({'jsonrpc': '2.0', 'method': 'ping'}) + line(AFTER))
        status, spy, values, _ = self.exchange(raw)
        self.assertEqual(status, 0)
        self.assertEqual(spy.calls, [])
        self.assertEqual(len(values), 3)
        self.assert_error(values[1])
        self.assert_ping(values[2])

    def test_request_byte_boundary_and_oversize_policy_unchanged(self):
        self.assertEqual((MAX_REQUEST, MAX_RESPONSE), (131072, 131072))
        empty = {'jsonrpc': '2.0', 'id': '', 'method': 'ping'}
        available = MAX_REQUEST - len(line(empty, ascii=False))
        for rid in ['x' * available, '🚀' * (available // 4) + 'x' * (available % 4)]:
            raw = line(empty | {'id': rid}, ascii=False)
            self.assertEqual(len(raw), MAX_REQUEST)
            status, spy, values, _ = self.exchange(line(INIT) + raw + line(AFTER))
            self.assertEqual(status, 0)
            self.assertEqual(spy.calls, [])
            self.assert_id(values[1]['id'], rid)
            self.assert_ping(values[2])
        status, spy, values, _ = self.exchange(b'x' * (MAX_REQUEST + 1) + line(AFTER))
        self.assertEqual(status, 2)
        self.assertEqual(spy.calls, [])
        self.assertEqual(len(values), 1)
        self.assert_error(values[0], message='request_limit')

    def test_unexpected_adapter_failure_is_not_swallowed(self):
        class Broken:
            def call(self, *args):
                raise RuntimeError('synthetic implementation failure')
        with self.assertRaises(RuntimeError):
            serve(Broken(), io.BytesIO(line(INIT) + line(request(42))), io.BytesIO())


if __name__ == '__main__':
    unittest.main()
