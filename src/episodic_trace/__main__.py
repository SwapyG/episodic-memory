"""Explicit local import only. Never execute commands or dereference evidence paths."""
import argparse
import json
import sys
from . import TraceError, import_batch, read_batch, validate, verify


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    v = sub.add_parser('validate', help='validate a standalone first batch')
    v.add_argument('--input', required=True)
    i = sub.add_parser('import', help='append one reviewed batch atomically')
    i.add_argument('--input', required=True)
    i.add_argument('--store', required=True)
    q = sub.add_parser('verify', help='check a stored trace without reading original sources')
    q.add_argument('--store', required=True)
    q.add_argument('--expected-head')
    args = parser.parse_args()
    try:
        if args.command == 'validate':
            batch = validate(read_batch(args.input))
            if batch['expected_head'] is not None:
                raise TraceError('first_batch_required')
            result = {'valid': True, 'events': len(batch['events']), 'authenticity': 'NOT_VERIFIED'}
        elif args.command == 'import':
            result = import_batch(args.input, args.store)
        else:
            result = verify(args.store, args.expected_head)
        print(json.dumps(result, sort_keys=True))
        return 0
    except TraceError as exc:
        print(json.dumps({'error': str(exc)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())
