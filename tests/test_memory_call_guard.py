import importlib.util
import io
import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

spec = importlib.util.spec_from_file_location('guard',
    pathlib.Path(__file__).resolve().parents[1] / 'tools/memory_call_guard.py')
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)


def line(value):
    return json.dumps(value, separators=(',', ':')).encode() + b'\n'


def request(rid, method='tools/call', name='memory_search'):
    return {'jsonrpc': '2.0', 'id': rid, 'method': method,
            'params': {'name': name, 'arguments': {}}}


class GuardTests(unittest.TestCase):
    def run_guard(self, messages, replies):
        source = io.BytesIO(b''.join(messages))
        target, forwarded = io.BytesIO(), io.BytesIO()
        code = guard.serve(source, target, forwarded, io.BytesIO(b''.join(replies)))
        return code, [json.loads(x) for x in target.getvalue().splitlines()], forwarded.getvalue()

    def test_eight_calls_forwarded_ninth_rejected(self):
        requests = [request(i) for i in range(9)]
        replies = [{'jsonrpc': '2.0', 'id': i, 'result': {}} for i in range(8)]
        code, outputs, forwarded = self.run_guard(list(map(line, requests)), list(map(line, replies)))
        self.assertEqual(code, 0)
        self.assertEqual(len(forwarded.splitlines()), 8)
        self.assertTrue(outputs[-1]['result']['isError'])
        self.assertEqual(json.loads(outputs[-1]['result']['content'][0]['text'])['error'], 'call_limit')

    def test_failed_write_attempt_consumes_budget_and_is_never_forwarded(self):
        requests = [request(0, name='memory_record')] + [request(i) for i in range(1, 9)]
        replies = [{'jsonrpc': '2.0', 'id': i, 'result': {}} for i in range(1, 8)]
        code, outputs, forwarded = self.run_guard(list(map(line, requests)), list(map(line, replies)))
        self.assertEqual(code, 0)
        self.assertEqual(len(forwarded.splitlines()), 7)
        self.assertEqual(json.loads(outputs[0]['result']['content'][0]['text'])['error'], 'operation_not_allowed')
        self.assertEqual(json.loads(outputs[-1]['result']['content'][0]['text'])['error'], 'call_limit')

    def test_notification_does_not_wait_for_response(self):
        notice = {'jsonrpc': '2.0', 'method': 'notifications/initialized'}
        ping = request('x', method='ping')
        code, outputs, forwarded = self.run_guard([line(notice), line(ping)],
            [line({'jsonrpc': '2.0', 'id': 'x', 'result': {}})])
        self.assertEqual(code, 0)
        self.assertEqual(len(forwarded.splitlines()), 2)
        self.assertEqual(outputs[0]['id'], 'x')

    def test_invalid_or_duplicate_requests_fail_closed(self):
        for raw in (b'[]\n', b'{"jsonrpc":"2.0","id":1,"id":2,"method":"ping"}\n',
                    b'x' * (guard.MAX_LINE + 1), line(request(True))):
            with self.subTest(raw=raw[:60]):
                code, _, forwarded = self.run_guard([raw], [])
                self.assertEqual(code, 2)
                self.assertEqual(forwarded, b'')

    def test_mismatched_backend_response_fails_closed(self):
        code, outputs, _ = self.run_guard([line(request(1))],
            [line({'jsonrpc': '2.0', 'id': True, 'result': {}})])
        self.assertEqual(code, 2)
        self.assertEqual(outputs, [])

    def test_actual_subprocess_stops_before_ninth_dispatch(self):
        backend = ('import json,sys\n'
                   'for line in sys.stdin:\n'
                   ' r=json.loads(line); print(json.dumps({"jsonrpc":"2.0","id":r["id"],"result":{"backend":True}}),flush=True)\n')
        messages = b''.join(line(request(i)) for i in range(9))
        path = pathlib.Path(__file__).resolve().parents[1] / 'tools/memory_call_guard.py'
        with tempfile.TemporaryDirectory() as tmp:
            budget = pathlib.Path(tmp) / 'budget'
            budget.write_text('0\n')
            budget.chmod(0o600)
            result = subprocess.run([sys.executable, str(path), '--budget', str(budget), '--', sys.executable, '-u', '-c', backend],
                                    input=messages, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        outputs = [json.loads(x) for x in result.stdout.splitlines()]
        self.assertEqual(sum(x['result'].get('backend') is True for x in outputs), 8)
        self.assertTrue(outputs[-1]['result']['isError'])

    def test_shared_budget_survives_process_restart(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'budget'
            path.write_text('0\n'); path.chmod(0o600)
            first, second = guard.SharedBudget(path), guard.SharedBudget(path)
            try:
                for _ in range(4): self.assertTrue(first.consume())
                for _ in range(4): self.assertTrue(second.consume())
                self.assertFalse(first.consume())
                self.assertEqual(path.read_text(), '8\n')
            finally:
                first.close(); second.close()

    def test_invalid_and_unsafe_budget_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / 'budget'
            path.write_text('broken\n'); path.chmod(0o600)
            budget = guard.SharedBudget(path)
            try:
                with self.assertRaises(ValueError): budget.consume()
            finally: budget.close()
            path.chmod(0o644)
            with self.assertRaises(ValueError): guard.SharedBudget(path)


if __name__ == '__main__':
    unittest.main()
