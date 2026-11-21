"""Frozen hand-authored synthetic families. Never run a policy to create truth."""

import random

from . import VERSION
from .common import digest, encode


# Source assertions and expected wording are deliberately declared separately.
# One family (including all size variants) belongs to exactly one split.
FAMILIES = {
    'timeouts': ('train', 'socket', 'socket timeout must be 250 ms.', 'numeric'),
    'symbols': ('train', 'parser', 'parser entry is src/reader.py::parse_frame.', 'file-symbol'),
    'revision': ('train', 'binary', 'binary format uses little-endian headers.', 'revision'),
    'negation': ('dev', 'telemetry', 'Do not enable telemetry in offline builds.', 'negation'),
    'recovery': ('dev', 'journal', 'journal replay must preserve operation ordering.', 'restart'),
    'overflow': ('dev', '', 'Never discard the pinned rollback requirement.', 'mandatory-overflow'),
    'unicode': ('dev', 'café', 'café symbol 名称 accepts 😀 and literal "\\n".', 'unicode'),
    'decision': ('test', 'checksum', 'checksum decision: use CRC32.', 'supersession'),
    'conflict': ('test', 'retention', 'retention must be 7 days.', 'contradiction'),
    'lexical_gap': ('test', 'request pacing', 'Throttle outbound connections to twelve per minute.', 'low-overlap'),
    'lexical_trap': ('test', 'release', 'Publishing requires signed manifests.', 'high-overlap'),
    'namespace': ('test', 'routing', 'routing target is internal-gateway.', 'isolation'),
    'empty': ('test', '', 'Material unrelated to the requested task.', 'negative-control'),
    'absent': ('test', 'encryption', 'The deployment discussion omitted cipher details.', 'impossible'),
    'crowded': ('test', 'cache', 'cache eviction must not remove locked entries.', 'budget-insufficient'),
    'unresolved': ('test', 'locking', 'locking requires a global mutex.', 'unresolved-conflict'),
}
TRUTH = {
    'timeouts': [('m000', 'socket timeout must be 250 ms.')],
    'symbols': [('m000', 'parser entry is src/reader.py::parse_frame.')],
    'revision': [('m000', 'binary format uses little-endian headers.')],
    'negation': [('m000', 'Do not enable telemetry in offline builds.')],
    'recovery': [('m000', 'journal replay must preserve operation ordering.')],
    'overflow': [('m000', 'Never discard the pinned rollback requirement.')],
    'unicode': [('m000', 'café symbol 名称 accepts 😀 and literal "\\n".')],
    'decision': [('m001', 'checksum decision: use SHA256.')],
    'conflict': [('m000', 'retention must be 7 days.'), ('m001', 'retention must be 30 days.')],
    'lexical_gap': [('m000', 'Throttle outbound connections to twelve per minute.')],
    'lexical_trap': [('m000', 'Publishing requires signed manifests.')],
    'namespace': [('m000', 'routing target is internal-gateway.')],
    'empty': [],
    'absent': [('unobserved', 'encryption requires AES256.')],
    'crowded': [('m000', 'cache eviction must not remove locked entries.')],
    'unresolved': [('m000', 'locking requires a global mutex.'), ('m001', 'locking forbids a global mutex.')],
}


def generate():
    cases = []
    for family_index, (family, (split, query, wording, label)) in enumerate(FAMILIES.items()):
        for horizon in (8, 80):
            seed = 20261121 + family_index * 100 + horizon
            rng = random.Random(seed)
            events = []

            def add(record_id, payload, *, project='alpha', fingerprint=None, state='active', supersedes=None, kind='note', polarity='unknown'):
                ordinal = len(events)
                events.append({'id': f'e{ordinal:03}', 'project': project, 'episode': f'ep{ordinal // 4:03}',
                               'payload': payload, 'record': {'id': record_id, 'kind': kind, 'polarity': polarity,
                               'state': state, 'fingerprint': fingerprint, 'supersedes': supersedes}})

            add('m000', wording, kind='constraint', polarity='negated' if family in ('negation', 'overflow', 'crowded') else 'unknown')
            for n in range(horizon):
                # Family-specific utility templates never serve as hidden oracle evidence.
                number = rng.randrange(1000000)
                filler = {'train': f'{family} compile log #{number:06} reports segment {n}.',
                          'dev': f'{family}: documentation sweep {n}; archived worksheet {number:06}.',
                          'test': f'{family} maintenance artifact {number:06} cycle {n}.'}[split]
                if family in ('lexical_trap', 'crowded'):
                    filler = query + ' ' + filler
                add(f'd{n:03}', filler)
                if n == horizon // 2:
                    if family == 'decision':
                        add('m001', 'checksum decision: use SHA256.', supersedes='m000', kind='decision')
                    elif family == 'conflict':
                        add('m001', 'retention must be 30 days.', kind='constraint')
                    elif family == 'unresolved':
                        add('m001', 'locking forbids a global mutex.', kind='constraint', polarity='negated')
            if family == 'revision':
                add('old-rev', 'binary format uses big-endian headers.', fingerprint='rev-old')
                add('proposal', 'binary format has variable endian headers.', state='provisional')
            if family == 'namespace':
                add('m000', 'routing target is public-gateway.', project='beta')
                add('foreign-only', 'routing target is external.', project='beta')
            pins = ['m000'] if family == 'overflow' else []
            budget = 1 if family == 'overflow' else (600 if family in ('crowded', 'unicode') else 4096)
            truth = [{'id': key, 'text': value} for key, value in TRUTH[family]]
            required = [item['id'] for item in truth]
            visible = {'project': 'alpha', 'query': query, 'fingerprint': 'rev-current', 'budget': budget,
                       'mandatory_ids': pins, 'events': events,
                       'recovery': {'episode': events[-1]['episode'], 'pending_steps': ['verify journal'],
                                    'caller_state': {'next': 'replay'}, 'later_payload': 'A later journal operation.'}
                                   if family == 'recovery' else None}
            oracle = {'required': required, 'constraints': required if family not in ('symbols', 'decision', 'absent') else [],
                      'relevant': required, 'expected': truth, 'unavailable': ['unobserved'] if family == 'absent' else [],
                      'conflicts': [required] if family in ('conflict', 'unresolved') else [],
                      'mandatory_overflow': family == 'overflow',
                      'recovery': {'pending_steps': ['verify journal'], 'caller_state': {'next': 'replay'},
                                   'later_payloads': ['A later journal operation.'], 'generation': 1, 'boundary':1, 'later_sequences':[2]}
                                  if family == 'recovery' else None}
            case = {'id': f'{family}-{horizon}', 'version': VERSION, 'split': split, 'seed': seed,
                    'family': family, 'template': family + '-v1', 'difficulty': 'long' if horizon == 80 else 'short',
                    'labels': [label, 'early-late', 'distractors', 'multi-episode'],
                    'baselines': ['B3'] if pins else ['B0', 'B1', 'B2', 'B3'], 'visible': visible, 'oracle': oracle}
            case['hash'] = digest(case)
            cases.append(case)
    manifest = {'version': VERSION, 'generator': 'synthetic-1', 'cases': cases}
    manifest['hash'] = digest(manifest)
    return manifest
