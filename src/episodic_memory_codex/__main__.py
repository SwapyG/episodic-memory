"""Bounded JSON-RPC/MCP over newline-delimited stdio; stdout contains protocol only."""
import argparse
import json
from pathlib import Path
import sys
import subprocess
from . import Adapter, TOOLS, MAX_REQUEST, encoded, configure
from episodic_memory import MemoryRuntimeError, InvalidInput


def pairs(items):
    result = {}
    for k, v in items:
        if k in result: raise InvalidInput('duplicate JSON key')
        result[k] = v
    return result


def serve(adapter, incoming=None, outgoing=None):
    incoming = incoming or sys.stdin.buffer; outgoing = outgoing or sys.stdout.buffer
    initialized = False
    while raw := incoming.readline(MAX_REQUEST + 1):
        rid = None
        try:
            if len(raw) > MAX_REQUEST:
                outgoing.write(encoded({'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'request_limit'}}) + b'\n')
                outgoing.flush(); return 2
            request = json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: (_ for _ in ()).throw(InvalidInput('nonfinite')))
            if type(request) is not dict or request.get('jsonrpc') != '2.0' or type(request.get('method')) is not str:
                raise InvalidInput('invalid request')
            request_id = request.get('id')
            if request_id is not None and type(request_id) not in (str, int): raise InvalidInput('invalid id')
            if type(request_id) is str:
                request_id.encode('utf-8')
            # Keep error correlation null until the ID is safe to serialize.
            rid = request_id
            method = request['method']; params = request.get('params', {})
            if 'id' not in request:
                if method.startswith('notifications/'): continue
                raise InvalidInput('missing id')
            if type(params) is not dict: raise InvalidInput('invalid params')
            if method == 'initialize':
                version = params.get('protocolVersion')
                if version not in ('2024-11-05', '2025-03-26', '2025-06-18', '2025-11-25'):
                    version = '2025-06-18'
                result = {'protocolVersion': version, 'capabilities': {'tools': {}},
                          'serverInfo': {'name': 'episodic-memory', 'version': '1.0.0'}}
                initialized = True
            elif not initialized:
                raise InvalidInput('not initialized')
            elif method == 'ping': result = {}
            elif method == 'tools/list': result = {'tools': TOOLS}
            elif method == 'tools/call':
                try:
                    data = adapter.call(params.get('name'), params.get('arguments', {}))
                    result = {'content': [{'type': 'text', 'text': encoded(data).decode()}], 'isError': False}
                except (MemoryRuntimeError, OSError, ValueError, TypeError, TimeoutError, subprocess.TimeoutExpired) as exc:
                    code = type(exc).__name__ if isinstance(exc, MemoryRuntimeError) else 'AdapterFailure'
                    result = {'content': [{'type': 'text', 'text': encoded({'error': code, 'action': 'Do not assume memory succeeded; verify inputs/store or report unavailable.'}).decode()}], 'isError': True}
            else:
                outgoing.write(encoded({'jsonrpc': '2.0', 'id': rid, 'error': {'code': -32601, 'message': 'method_not_found'}}) + b'\n')
                outgoing.flush(); continue
            response = {'jsonrpc': '2.0', 'id': rid, 'result': result}
        except (ValueError, TypeError, UnicodeError, RecursionError, MemoryRuntimeError):
            response = {'jsonrpc': '2.0', 'id': rid, 'error': {'code': -32600, 'message': 'invalid_request'}}
        outgoing.write(encoded(response) + b'\n'); outgoing.flush()
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['setup', 'serve', 'call'])
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--configure', action='store_true')
    parser.add_argument('--tool'); parser.add_argument('--arguments', default='{}')
    args = parser.parse_args()
    try:
        adapter = Adapter(args.root)
        if args.command == 'serve': return serve(adapter)
        if args.command == 'setup':
            result = adapter.setup()
            if args.configure:
                launcher = Path(__file__).resolve().parents[2] / 'scripts/codex_memory.py'
                result['config'] = configure(args.root, launcher if launcher.is_file() else None)
        else:
            result = adapter.call(args.tool, json.loads(args.arguments, object_pairs_hook=pairs))
        print(encoded(result).decode())
        return 0
    except (MemoryRuntimeError, OSError, ValueError, TypeError) as exc:
        print(type(exc).__name__ if isinstance(exc, MemoryRuntimeError) else 'AdapterFailure', file=sys.stderr)
        return 2


if __name__ == '__main__': sys.exit(main())
