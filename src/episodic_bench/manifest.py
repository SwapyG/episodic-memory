"""Validation and oracle-only checks; policies must not import this module."""

import re
from itertools import combinations

from . import BASELINES, VERSION, ManifestError
from .common import digest, encode


def require(condition, message='invalid manifest'):
    if not condition:
        raise ManifestError(message)


def keys(value, expected):
    require(type(value) is dict and set(value) == set(expected.split()))


def integer(value, low, high):
    require(type(value) is int and low <= value <= high)


def identifier(value):
    require(type(value) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', value) is not None)


def string(value, size):
    require(type(value) is str)
    try:
        require(len(value.encode('utf-8')) <= size)
    except UnicodeError:
        raise ManifestError('invalid Unicode') from None


def catalog(visible):
    """Independent declared chronology/state, not Store.get_record or FTS output."""
    result = {}
    for event in visible['events']:
        record = event['record']
        key = (event['project'], record['id'])
        if record['supersedes'] is not None:
            prior = (event['project'], record['supersedes'])
            require(prior in result and result[prior]['state'] != 'superseded')
            result[prior] = result[prior] | {'state': 'superseded'}
        require(key not in result)
        result[key] = dict(record, text=event['payload'], event=event['id'], project=event['project'])
    return result


def validate(manifest):
    try:
        _validate(manifest)
    except (TypeError, KeyError, ValueError, UnicodeError, RecursionError):
        raise ManifestError('malformed manifest') from None
    return manifest


def _validate(manifest):
    keys(manifest, 'version generator cases hash')
    require(manifest['version'] == VERSION and manifest['generator'] == 'synthetic-1')
    require(digest({k:v for k,v in manifest.items() if k != 'hash'}) == manifest['hash'], 'dataset hash mismatch')
    require(type(manifest['cases']) is list and 1 <= len(manifest['cases']) <= 64)
    require(len(encode(manifest)) <= 8 * 1024 * 1024)
    seen, families, templates, signatures = set(), {}, {}, []
    for case in manifest['cases']:
        keys(case, 'id version split seed family template difficulty labels baselines visible oracle hash')
        require(digest({k:v for k,v in case.items() if k != 'hash'}) == case['hash'], 'case hash mismatch')
        for name in ('id', 'family', 'template'):
            identifier(case[name])
        require(case['id'] not in seen); seen.add(case['id'])
        require(case['version'] == VERSION and case['split'] in ('train', 'dev', 'test'))
        integer(case['seed'], 0, 2**31-1)
        require(case['difficulty'] in ('short', 'long'))
        require(type(case['labels']) is list and case['labels'] and all(type(v) is str for v in case['labels']))
        for groups, field in ((families, 'family'), (templates, 'template')):
            require(groups.setdefault(case[field], case['split']) == case['split'], 'cross-split family/template')
        require(type(case['baselines']) is list and case['baselines'] and len(set(case['baselines'])) == len(case['baselines']))
        require(set(case['baselines']) <= set(BASELINES))
        visible, oracle = case['visible'], case['oracle']
        keys(visible, 'project query fingerprint budget mandatory_ids events recovery')
        identifier(visible['project']); string(visible['query'], 1024); string(visible['fingerprint'], 256)
        require(bool(visible['fingerprint'])); integer(visible['budget'], 1, 131072)
        require(type(visible['mandatory_ids']) is list and len(visible['mandatory_ids']) <= 50)
        for value in visible['mandatory_ids']:
            identifier(value)
        require(len(set(visible['mandatory_ids'])) == len(visible['mandatory_ids']))
        require(type(visible['events']) is list and 1 <= len(visible['events']) <= 512)
        event_ids = set()
        for event in visible['events']:
            keys(event, 'id project episode payload record')
            for key in ('id', 'project', 'episode'):
                identifier(event[key])
            require(event['id'] not in event_ids); event_ids.add(event['id'])
            string(event['payload'], 8192)
            signatures.append((case['split'], frozenset(re.findall(r'[a-z_]+|[^\x00-\x7f]', event['payload'].lower()))))
            record = event['record']; keys(record, 'id kind polarity state fingerprint supersedes')
            identifier(record['id'])
            require(record['kind'] in ('note', 'constraint', 'fact', 'decision'))
            require(record['polarity'] in ('affirmed', 'negated', 'unknown'))
            require(record['state'] in ('active', 'provisional'))
            if record['fingerprint'] is not None:
                string(record['fingerprint'], 256); require(bool(record['fingerprint']))
            if record['supersedes'] is not None:
                identifier(record['supersedes']); require(record['state'] == 'active')
        pool = catalog(visible)
        current = {key[1] for key, rec in pool.items() if key[0] == visible['project'] and rec['state'] == 'active'
                   and rec['fingerprint'] in (None, visible['fingerprint'])}
        require(set(visible['mandatory_ids']) <= current)
        require(not visible['mandatory_ids'] or case['baselines'] == ['B3'], 'pinned baselines must be inapplicable')
        keys(oracle, 'required constraints relevant expected unavailable conflicts mandatory_overflow recovery')
        for field in ('required', 'constraints', 'relevant', 'unavailable'):
            values = oracle[field]
            require(type(values) is list and len(values) <= 50 and len(set(values)) == len(values))
            for value in values:
                identifier(value)
        required = set(oracle['required'])
        require(set(oracle['constraints']) <= required <= set(oracle['relevant']))
        require(set(oracle['unavailable']) <= required)
        require(set(oracle['relevant']) <= current | set(oracle['unavailable']))
        require(type(oracle['expected']) is list)
        require({value['id'] for value in oracle['expected']} == required and len(oracle['expected']) == len(required))
        for expected in oracle['expected']:
            keys(expected, 'id text'); string(expected['text'], 8192)
            key = (visible['project'], expected['id'])
            if expected['id'] in oracle['unavailable']:
                require(key not in pool)
            else:
                require(expected['id'] in current and pool[key]['text'] == expected['text'], 'oracle/source disagreement')
            signature = set(re.findall(r'[a-z_]+|[^\x00-\x7f]', expected['text'].lower()))
            signatures.append((case['split'], frozenset(signature)))
        require(type(oracle['conflicts']) is list)
        for group in oracle['conflicts']:
            require(type(group) is list and len(set(group)) == len(group) and len(group) >= 2 and set(group) <= required)
        require(type(oracle['mandatory_overflow']) is bool)
        if oracle['mandatory_overflow']:
            require(bool(visible['mandatory_ids']) and visible['budget'] == 1 and visible['query'] == '')
        if visible['recovery'] is None:
            require(oracle['recovery'] is None)
        else:
            r = visible['recovery']; keys(r, 'episode pending_steps caller_state later_payload')
            require((visible['project'], r['episode']) in {(e['project'],e['episode']) for e in visible['events']})
            require(r['pending_steps'] == ['verify journal'] and r['caller_state'] == {'next':'replay'})
            string(r['later_payload'], 8192)
            require(oracle['recovery'] == {'pending_steps': ['verify journal'], 'caller_state': {'next':'replay'},
                                         'later_payloads': [r['later_payload']], 'generation':1, 'boundary':1, 'later_sequences':[2]})
    for (split_a, a), (split_b, b) in combinations(set(signatures), 2):
        if split_a != split_b and a and b:
            require(len(a & b) / len(a | b) < .8, 'near-duplicate expected wording crosses splits')
