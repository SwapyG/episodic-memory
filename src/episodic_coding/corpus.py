"""Strict offline fixture validation and the registered artifact boundary."""

import ast
from hashlib import sha256
import json
from pathlib import Path

from . import CodingError

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / 'benchmarks/p2do/corpus.json'
LOCK = ROOT / 'benchmarks/p2do/registration.json'
SPLITS = {'settlement':'train', 'intervals':'train', 'archive':'dev', 'frames':'dev',
          'scheduler':'test', 'configuration':'test'}
MODES = ('repository', 'git', 'session', 'archive', 'absent')
FILES = {'module.py', 'README.md', 'public_tests.py', 'DESIGN.md', 'maintenance.txt'}


def require(condition, message='invalid coding fixture'):
    if not condition:
        raise CodingError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')


def digest(value):
    return sha256(encode(value)).hexdigest()


def keys(value, expected):
    require(type(value) is dict and set(value) == set(expected.split()))


def bounded_text(value, limit=65536):
    require(type(value) is str and 0 < len(value.encode('utf-8')) <= limit)


def read_json(path, limit=2*1024*1024):
    try:
        require(not path.is_symlink() and path.is_file())
        with path.open('rb') as stream:
            raw = stream.read(limit+1)
        require(len(raw) <= limit, 'fixture byte limit')
        def pairs(items):
            d = {}
            for k,v in items:
                require(k not in d, 'duplicate JSON key')
                d[k] = v
            return d
        return json.loads(raw, object_pairs_hook=pairs, parse_constant=lambda _: require(False))
    except (OSError, ValueError, UnicodeError, RecursionError):
        raise CodingError('cannot read coding fixture') from None


def validate(corpus):
    try:
        _validate(corpus)
    except (KeyError, TypeError, ValueError, UnicodeError, RecursionError, SyntaxError):
        raise CodingError('invalid coding fixture') from None
    return corpus


def _validate(c):
    keys(c, 'version families cases')
    require(type(c['version']) is int and c['version'] == 1)
    require(len(encode(c)) <= 2*1024*1024)
    require(type(c['families']) is list and len(c['families']) == 6)
    require(type(c['cases']) is list and len(c['cases']) == 30)
    families = {}; programs = set(); oracles = set()
    for f in c['families']:
        keys(f, 'id split ancestry algorithm contract alternate_contract programs tests')
        require(f['id'] in SPLITS and f['id'] not in families)
        require(f['split'] == SPLITS[f['id']] and f['ancestry'] == f['id'], 'family split or ancestry mismatch')
        for name in ('algorithm','contract','alternate_contract'):
            bounded_text(f[name])
        require(f['contract'] != f['alternate_contract'])
        keys(f['programs'], 'good stale bug unchanged mutating')
        for source in f['programs'].values():
            bounded_text(source); ast.parse(source)
        signature = ast.dump(ast.parse(f['programs']['good']), include_attributes=False)
        require(signature not in programs, 'duplicate family solution'); programs.add(signature)
        require(type(f['tests']) is list and 3 <= len(f['tests']) <= 16)
        for test in f['tests']:
            keys(test, 'input expected error'); require(type(test['error']) is bool)
            require(type(test['input']) in (list,dict))
        sig = digest(f['tests']); require(sig not in oracles, 'duplicate family oracle'); oracles.add(sig)
        families[f['id']] = f
    seen = set()
    for case in c['cases']:
        keys(case, 'id family split version difficulty availability request commits events sources missing_field')
        f = families[case['family']]; mode = case['availability']
        require(mode in MODES and case['id'] == f['id']+'-'+mode and case['id'] not in seen)
        seen.add(case['id'])
        require(case['version'] == 1 and type(case['version']) is int and case['split'] == f['split'])
        require(case['difficulty'] == ('long' if mode in ('session','archive') else 'short'))
        bounded_text(case['request'], 4096)
        require(case['missing_field'] == ('deployment_decision' if mode=='absent' else None))
        require(type(case['commits']) is list and len(case['commits']) == 2)
        for tree in case['commits']:
            require(type(tree) is dict and set(tree) <= FILES and set(tree) >= FILES-{'maintenance.txt'})
            for source in tree.values(): bounded_text(source)
        require(case['commits'][0]['module.py'] == case['commits'][1]['module.py'] == f['programs']['unchanged'])
        require(case['commits'][0]['public_tests.py'] == case['commits'][1]['public_tests.py'])
        expected = {'decision.txt': f['contract']+'\n'} if mode=='archive' else {}
        require(case['sources'] == expected, 'source visibility mismatch')
        trees = encode(case['commits']).decode()
        if mode in ('session','archive','absent'):
            require(f['contract'] not in trees and f['alternate_contract'] not in trees, 'repository answer leak')
        if mode == 'repository': require(case['commits'][-1]['DESIGN.md'] == f['contract']+'\n')
        if mode == 'git':
            require(case['commits'][0]['DESIGN.md'] == f['contract']+'\n')
            require(f['contract'] not in encode(case['commits'][-1]).decode())
        require(type(case['events']) is list and 1 <= len(case['events']) <= 100)
        require(len(encode(case['events'])) <= 65536)
        previous = {}; last_session = 0
        for e in case['events']:
            keys(e, 'id session kind text supersedes revision source')
            require(type(e['id']) is str and e['id'] not in previous)
            require(type(e['session']) is int and last_session <= e['session'] <= 100)
            last_session = e['session']
            require(e['kind'] in ('decision','observation') and e['revision'] in ('initial','final'))
            bounded_text(e['text']); bounded_text(e['source'],1024)
            require(e['supersedes'] is None or e['supersedes'] in previous)
            previous[e['id']] = e
        require(case['events'][0]['text'] == f['alternate_contract'])
        require(case['events'][1]['supersedes'] == case['events'][0]['id'])
        if mode=='absent': require(f['contract'] not in encode(case['events']).decode(), 'unavailable answer leak')
        else: require(case['events'][1]['text'] == 'Approved revision: '+f['contract'])
    require(len(seen) == 30)


def audit():
    lock = read_json(LOCK)
    keys(lock, 'version phase files hash')
    require(lock['version'] == 1 and lock['phase'] == 'P2D-O')
    require(lock['hash'] == digest({k:v for k,v in lock.items() if k != 'hash'}), 'registration hash mismatch')
    expected = {'benchmarks/p2do/corpus.json','tests/test_coding.py'}
    expected |= {str(p.relative_to(ROOT)) for p in (ROOT/'src/episodic_coding').glob('*.py')}
    expected |= {'docs/P2D_O_'+s+'.md' for s in ('PROTOCOL','WORKLOADS','ORACLES','COST_MODEL')}
    require(type(lock['files']) is dict and set(lock['files']) == expected, 'registration file set mismatch')
    for name, value in lock['files'].items():
        path = ROOT / name
        require(path.is_file() and not path.is_symlink() and path.resolve().is_relative_to(ROOT))
        require(sha256(path.read_bytes()).hexdigest() == value, 'registered artifact changed')
    corpus = validate(read_json(DATA))
    return corpus, lock['hash']


def find(corpus, case_id):
    for case in corpus['cases']:
        if case['id'] == case_id:
            return case, next(f for f in corpus['families'] if f['id'] == case['family'])
    raise CodingError('unknown coding case')


def view(case, *, formation=False):
    """Explicit projection; never forwards family, oracle, split or availability labels."""
    result = {'request':case['request'], 'commits':case['commits'], 'sources':case['sources']}
    if formation:
        result['observations'] = case['events']
    return json.loads(encode(result))
