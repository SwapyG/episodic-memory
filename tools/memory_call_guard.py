"""Experimental single-process MCP call limiter; not yet wired to Codex.

This guard bounds requests *through this process only*. It does not constrain
other processes, direct database access, connectors, or server restarts.
"""
import fcntl
import json
import os
import stat
import subprocess
import sys

MAX_LINE = 131072
MAX_CALLS = 8
READ_ONLY = frozenset(('memory_status', 'memory_search', 'memory_inventory', 'memory_inspect'))


def encode(value):
    return (json.dumps(value, ensure_ascii=True, separators=(',', ':')) + '\n').encode()


def unique_pairs(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError('duplicate key')
        value[key] = item
    return value


class SharedBudget:
    """Fail-closed counter shared by cooperating guard processes."""

    def __init__(self, path):
        self.fd = os.open(path, os.O_RDWR | os.O_NOFOLLOW)
        info = os.fstat(self.fd)
        if not stat.S_ISREG(info.st_mode) or info.st_uid != os.geteuid() or info.st_mode & 0o077:
            os.close(self.fd)
            raise ValueError('unsafe budget file')

    def consume(self):
        fcntl.flock(self.fd, fcntl.LOCK_EX)
        try:
            raw = os.pread(self.fd, 32, 0)
            if not raw.endswith(b'\n') or not raw[:-1].isdigit():
                raise ValueError('invalid budget state')
            value = int(raw[:-1])
            if not 0 <= value <= MAX_CALLS:
                raise ValueError('invalid budget state')
            if value == MAX_CALLS:
                return False
            encoded = str(value + 1).encode() + b'\n'
            os.pwrite(self.fd, encoded, 0)
            os.ftruncate(self.fd, len(encoded))
            os.fsync(self.fd)
            return True
        finally:
            fcntl.flock(self.fd, fcntl.LOCK_UN)

    def close(self):
        os.close(self.fd)


def serve(incoming, outgoing, child_in, child_out, budget=None):
    calls = 0
    while True:
        line = incoming.readline(MAX_LINE + 1)
        if not line:
            return 0
        if len(line) > MAX_LINE or not line.endswith(b'\n'):
            return 2
        try:
            request = json.loads(line, object_pairs_hook=unique_pairs,
                                 parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
            if type(request) is not dict or request.get('jsonrpc') != '2.0':
                return 2
            method = request.get('method')
            if type(method) is not str:
                return 2
            rid = request.get('id')
            if 'id' in request and rid is not None and type(rid) not in (str, int):
                return 2
            if method == 'tools/call':
                calls += 1  # Every attempted dispatch, including rejected attempts.
                permitted = budget.consume() if budget is not None else calls <= MAX_CALLS
                params = request.get('params')
                name = params.get('name') if type(params) is dict else None
                if 'id' not in request:
                    return 2
                if not permitted or name not in READ_ONLY:
                    reason = 'call_limit' if not permitted else 'operation_not_allowed'
                    outgoing.write(encode({'jsonrpc': '2.0', 'id': rid,
                        'result': {'content': [{'type': 'text', 'text': json.dumps({'error': reason})}],
                                   'isError': True}}))
                    outgoing.flush()
                    continue
            elif method not in ('initialize', 'tools/list', 'ping') and not method.startswith('notifications/'):
                return 2
            if 'id' not in request and not method.startswith('notifications/'):
                return 2
            child_in.write(line)
            child_in.flush()
            if 'id' not in request:
                continue
            response = child_out.readline(MAX_LINE + 1)
            if not response or len(response) > MAX_LINE or not response.endswith(b'\n'):
                return 2
            parsed = json.loads(response, object_pairs_hook=unique_pairs)
            if type(parsed) is not dict or type(parsed.get('id')) is not type(rid) or parsed.get('id') != rid:
                return 2
            outgoing.write(response)
            outgoing.flush()
        except (ValueError, TypeError, UnicodeError, OSError):
            return 2


def main(argv):
    if len(argv) < 4 or argv[0] != '--budget' or argv[2] != '--':
        return 2
    budget = SharedBudget(argv[1])
    child = subprocess.Popen(argv[3:], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    try:
        return serve(sys.stdin.buffer, sys.stdout.buffer, child.stdin, child.stdout, budget)
    finally:
        budget.close()
        child.stdin.close()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
