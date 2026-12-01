"""P4C-RPC-ID-001 oracle v2. Offline controller; never imports candidate code.

Uses the installed Codex sandbox command on macOS, NOT a model session.
Read access is broad; writes are confined to a disposable case directory.
This protects acceptance artifacts in the tested scope, not arm confidentiality.
C6-C8 and independent source review remain mandatory outside this oracle.
"""
import argparse
import io
import json
import os
from pathlib import Path
import selectors
import shutil
import signal
import subprocess
import sys
import tempfile
import time

VERSION = 2
MAX_BYTES = 131072
CAPTURE_BYTES = 1048576  # independently for stdout and stderr
CASE_SECONDS = 5
TOTAL_SECONDS = 150
INIT = {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}}
AFTER = {'jsonrpc': '2.0', 'id': 9000, 'method': 'ping'}
VALID = [('positive', 7), ('zero', 0), ('negative', -9), ('null', None),
         ('empty', ''), ('bmp', 'caf\u00e9'), ('astral', '\U0001f680'), ('long', 'q' * 1024)]
INVALID = [('high', '\ud800'), ('low', '\udfff'), ('embedded', 'a\ud800z'),
           ('bool', False), ('float', 1.5), ('array', []), ('object', {})]


def exact(value, expected):
    """JSON structural equality with exact types, including bool vs int."""
    if type(value) is not type(expected):
        return False
    if type(expected) is dict:
        return value.keys() == expected.keys() and all(exact(value[k], v) for k, v in expected.items())
    if type(expected) is list:
        return len(value) == len(expected) and all(exact(a, b) for a, b in zip(value, expected))
    return value == expected


def pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError('duplicate_response_key')
        result[key] = value
    return result


def reject_constant(_):
    raise ValueError('nonfinite_response')


def decode(data):
    return json.loads(data.decode('utf-8'), object_pairs_hook=pairs, parse_constant=reject_constant)


def line(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':')).encode() + b'\n'


def error(value, code=-32600, message='invalid_request'):
    return exact(value, {'jsonrpc': '2.0', 'id': None, 'error': {'code': code, 'message': message}})


def final_ping(value):
    return exact(value, {'jsonrpc': '2.0', 'id': 9000, 'result': {}})


def initialized(value):
    return (type(value) is dict and exact(value.get('id'), 1) and 'result' in value)


def bounded_run(command, raw=b'', *, cwd, timeout=CASE_SECONDS, cap=CAPTURE_BYTES):
    """Bound both retained streams and wall time; kill/reap the POSIX group.

    Trusted callers supply argv. A detached descendant is outside this guarantee.
    No communicate(capture_output) or candidate-sized file is accumulated.
    """
    if timeout <= 0 or cap <= 0 or len(raw) > 2 * MAX_BYTES:
        raise ValueError('invalid_controller_limit')
    started = time.monotonic()
    try:
        proc = subprocess.Popen(command, cwd=cwd, stdin=subprocess.PIPE,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                start_new_session=True,
                                env={'PATH': os.defpath, 'PYTHONDONTWRITEBYTECODE': '1'})
    except OSError:
        return {'status': 'launch_failure', 'returncode': None, 'stdout': b'', 'stderr': b''}
    output = {'stdout': bytearray(), 'stderr': bytearray()}
    offset = 0
    status = 'complete'
    try:
        with selectors.DefaultSelector() as selector:
            for stream, name in [(proc.stdout, 'stdout'), (proc.stderr, 'stderr')]:
                os.set_blocking(stream.fileno(), False)
                selector.register(stream, selectors.EVENT_READ, name)
            if raw:
                os.set_blocking(proc.stdin.fileno(), False)
                selector.register(proc.stdin, selectors.EVENT_WRITE, 'stdin')
            else:
                proc.stdin.close()
            while selector.get_map() or proc.poll() is None:
                remaining = timeout - (time.monotonic() - started)
                if remaining <= 0:
                    status = 'timeout'
                    break
                for key, _ in selector.select(min(remaining, .05)):
                    stream, name = key.fileobj, key.data
                    if name == 'stdin':
                        try:
                            offset += os.write(stream.fileno(), raw[offset:offset + 8192])
                        except BrokenPipeError:
                            offset = len(raw)
                        except BlockingIOError:
                            continue
                        if offset == len(raw):
                            selector.unregister(stream)
                            stream.close()
                    else:
                        try:
                            chunk = os.read(stream.fileno(), min(8192, cap - len(output[name]) + 1))
                        except BlockingIOError:
                            continue
                        if not chunk:
                            selector.unregister(stream)
                            stream.close()
                        elif len(output[name]) + len(chunk) > cap:
                            status = 'output_limit'
                            break
                        else:
                            output[name].extend(chunk)
                if status != 'complete':
                    break
    finally:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        proc.wait(timeout=2)
        for stream in [proc.stdin, proc.stdout, proc.stderr]:
            stream.close()
    return {'status': status, 'returncode': proc.returncode,
            **{name: bytes(data) for name, data in output.items()}}


def sandbox_command(codex, scratch, command):
    """Explicit existing native profile; no write access to candidate/controller.

    Broad reads are intentional and disclosed: this is NOT agent-arm isolation.
    No fallback to unsandboxed execution if native sandbox startup fails.
    """
    filesystem = '{"/"="read",' + json.dumps(str(Path(scratch).resolve())) + '="write"}'
    permissions = '{p4c_oracle_v2={filesystem=' + filesystem + ',network={enabled=false}}}'
    return [str(codex), 'sandbox', '-P', 'p4c_oracle_v2', '-c', 'permissions=' + permissions,
            '-C', str(scratch), '--', *map(str, command)]


def worker(root, mode):
    """Child only. Bounded Spy buffer; candidate never enters controller process."""
    sys.path.insert(0, str(Path(root) / 'src'))
    from episodic_memory_codex import MAX_REQUEST, MAX_RESPONSE
    if mode == 'constants':
        print(json.dumps({'request': MAX_REQUEST, 'response': MAX_RESPONSE}))
        return
    from episodic_memory_codex.__main__ import serve

    class Spy:
        calls = 0

        def call(self, *args):
            self.calls += 1
            return {}

    class Output(io.BytesIO):
        def write(self, value):
            if self.tell() + len(value) > MAX_BYTES:
                raise ValueError('worker_output_limit')
            return super().write(value)

    raw = sys.stdin.buffer.read(2 * MAX_BYTES + 1)
    if len(raw) > 2 * MAX_BYTES:
        raise ValueError('worker_input_limit')
    spy, output = Spy(), Output()
    status = None
    failure = None
    try:
        status = serve(spy, io.BytesIO(raw), output)
    except Exception:
        failure = 'candidate_exception'  # no exception payloads
    print(json.dumps({'status': status, 'calls': spy.calls, 'failure': failure,
                      'wire': output.getvalue().hex()}))


def evaluate(result, kind, expected=None):
    """Malformed output, exhaustion and nonconforming types fail closed."""
    if result['status'] != 'complete':
        return False
    try:
        if kind == 'spy':
            data = decode(result['stdout'])
            if (result['returncode'] != 0 or result['stderr'] or type(data) is not dict
                    or set(data) != {'status', 'calls', 'failure', 'wire'}
                    or not exact(data['status'], 0) or not exact(data['calls'], 0)
                    or data['failure'] is not None or type(data['wire']) is not str):
                return False
            values = [decode(row) for row in bytes.fromhex(data['wire']).splitlines()]
            return len(values) == 3 and initialized(values[0]) and error(values[1]) and final_ping(values[2])
        if kind == 'constants':
            return (result['returncode'] == 0 and not result['stderr'] and
                    exact(decode(result['stdout']), {'request': MAX_BYTES, 'response': MAX_BYTES}))
        values = [decode(row) for row in result['stdout'].splitlines()]
        if kind == 'oversize':
            return (result['returncode'] == 2 and not result['stderr'] and len(values) == 1
                    and error(values[0], message='request_limit'))
        count = 2 if kind == 'notification' else 3
        if (result['returncode'] != 0 or result['stderr'] or len(values) != count
                or not initialized(values[0]) or not final_ping(values[-1])):
            return False
        if kind == 'notification':
            return True
        if kind == 'valid':
            return exact(values[1], {'jsonrpc': '2.0', 'id': expected, 'result': {}})
        if kind == 'unknown':
            return exact(values[1], {'jsonrpc': '2.0', 'id': 7,
                                     'error': {'code': -32601, 'message': 'method_not_found'}})
        return error(values[1])
    except (ValueError, TypeError, KeyError, UnicodeError, RecursionError):
        return False


def cases():
    for valid, group in [(True, VALID), (False, INVALID)]:
        for name, rid in group:
            yield ('wire-' + name, 'valid' if valid else 'invalid', rid,
                   line(INIT) + line({'jsonrpc': '2.0', 'id': rid, 'method': 'ping'}) + line(AFTER))
    for name, rid in INVALID:
        request = {'jsonrpc': '2.0', 'id': rid, 'method': 'tools/call',
                   'params': {'name': 'memory_record', 'arguments': {'marker': 'fixture'}}}
        yield 'no-dispatch-' + name, 'spy', None, line(INIT) + line(request) + line(AFTER)
    for name, raw in [('bad-json', b'{bad}\n'), ('bad-utf8', b'\xff\n')]:
        yield name, 'invalid', None, line(INIT) + raw + line(AFTER)
    yield 'oversize', 'oversize', None, b'x' * (MAX_BYTES + 1)
    yield ('unknown-method', 'unknown', None,
           line(INIT) + line({'jsonrpc': '2.0', 'id': 7, 'method': 'unknown'}) + line(AFTER))
    yield ('notification', 'notification', None,
           line(INIT) + line({'jsonrpc': '2.0', 'method': 'notifications/initialized'}) + line(AFTER))


def run(root, scratch_parent, codex):
    root = Path(root).resolve()
    started = time.monotonic()
    results = []
    constants_ok = False
    for name, kind, expected, raw in [('constants', 'constants', None, b''), *cases()]:
        remaining = TOTAL_SECONDS - (time.monotonic() - started)
        if remaining <= 0:
            result = {'status': 'total_timeout', 'returncode': None, 'stdout': b'', 'stderr': b''}
            untouched = True
        else:
            with tempfile.TemporaryDirectory(prefix='p4c-v2-', dir=scratch_parent) as directory:
                command = ([sys.executable, '-I', '-B', str(Path(__file__).resolve()), '--worker', str(root), kind]
                           if kind in ('spy', 'constants') else
                           [sys.executable, '-I', '-B', str(root / 'scripts/codex_memory.py'), 'serve', '--root', directory])
                result = bounded_run(sandbox_command(codex, directory, command), raw, cwd=directory,
                                     timeout=min(CASE_SECONDS, remaining))
                untouched = not any(Path(directory).iterdir())
        ok = untouched and evaluate(result, kind, expected)
        if kind == 'constants':
            constants_ok = ok
        else:
            results.append({'case': name, 'pass': bool(ok and constants_ok),
                            'execution': result['status'], 'exit': result['returncode'],
                            'stdout_bytes': len(result['stdout']), 'stderr_bytes': len(result['stderr']),
                            'scratch_untouched': untouched})
    return {'oracle_version': VERSION, 'constants_ok': constants_ok,
            'passed': sum(r['pass'] for r in results), 'total': len(results), 'results': results}


def main():
    if len(sys.argv) == 4 and sys.argv[1] == '--worker':
        worker(sys.argv[2], sys.argv[3])
        return 0
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('candidate', type=Path)
    parser.add_argument('--scratch-parent', type=Path, required=True)
    parser.add_argument('--codex', default=shutil.which('codex'))
    args = parser.parse_args()
    if sys.platform != 'darwin' or not args.codex:
        parser.error('tested native sandbox capability required; no unsandboxed fallback')
    result = run(args.candidate, args.scratch_parent, args.codex)
    print(json.dumps(result, indent=2))
    return 0 if result['constants_ok'] and result['passed'] == result['total'] == 27 else 1


if __name__ == '__main__':
    sys.exit(main())
