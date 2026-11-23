"""Explicit offline commands; no full-campaign, model or arbitrary-code interface."""

import argparse
import json
import sys

from . import CodingError
from .corpus import audit
from .runtime import smoke, verify


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('audit')
    p=sub.add_parser('smoke'); p.add_argument('--cases',required=True); p.add_argument('--out',required=True)
    p=sub.add_parser('verify'); p.add_argument('--out',required=True)
    args=parser.parse_args(argv)
    try:
        if args.command=='audit':
            corpus,registration=audit()
            result={'families':len(corpus['families']),'conditions':len(corpus['cases']),'registration':registration}
        elif args.command=='smoke': result=smoke(args.cases.split(','),args.out)
        else: result=verify(args.out)
    except (CodingError,OSError):
        print('offline coding operation rejected',file=sys.stderr)
        return 2
    print(json.dumps(result,sort_keys=True))
    return 0


if __name__=='__main__':
    sys.exit(main())
