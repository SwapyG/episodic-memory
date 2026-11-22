"""Descriptive P2B analysis; no policy execution or metric redefinition."""

from collections import Counter
import json
import math
from statistics import median

from . import ArtifactError
from .manifest import catalog
from .metrics import aggregate, ratio, score
from .common import encode
from .policies import Outcome
from .runner import source_map


def subsets(manifest, rows):
    common = {c['id'] for c in manifest['cases'] if set(c['baselines']) == {'B0','B1','B2','B3'}}
    return {'all':rows, 'common':[r for r in rows if r['case'] in common],
            **{s:[r for r in rows if r['split']==s] for s in ('train','dev','test')}}


def failures(case, row, ranked):
    """Classify exact evidence loss, not counterfactual algorithm improvements."""
    v, oracle = case['visible'], case['oracle']
    pool = catalog(v)
    data = json.loads(row['outcome']['payload']) if row['outcome']['payload'] is not None else None
    records = data['records'] if data else []
    selected = [r['record_id'] for r in records]
    exact = set()
    for record in records:
        single = Outcome('ok',encode(dict(data,records=[record])))
        checked = score(case,single,source_map(v),stable=row['stable'],recovery=row['recovery'])
        if checked['metrics']['required_recall']['numerator']:
            exact.add(record['record_id'])
    missing = []
    for rid in oracle['required']:
        record = next((r for r in records if r['record_id']==rid),None)
        if rid in exact:
            continue
        rank = ranked.index(rid)+1 if rid in ranked else None
        ref = pool.get((v['project'],rid))
        if not row['score']['applicable']:
            cause = 'inapplicable_contract'
        elif rid in oracle['unavailable']:
            cause = 'unavailable_source'
        elif row['outcome']['status'] in ('overflow','required_overflow'):
            cause = row['outcome']['status']
        elif ref is None or ref['state']!='active' or ref['fingerprint'] not in (None,v['fingerprint']):
            cause = 'ineligible_source'
        elif record is not None:
            cause = 'fidelity_failure'
        elif row['baseline'] in ('B2','B3'):
            cause = 'lexical_miss' if rank is None else 'ranking_at_candidate_cap' if rank>50 else 'candidate_packing_loss'
        elif row['baseline']=='B1':
            cause = 'recency_packing_loss'
        else:
            cause = 'unexpected_full_history_loss'
        missing.append({'id':rid,'cause':cause,'lexical_rank':rank})
    return {'case':case['id'],'family':case['family'],'split':case['split'],'baseline':row['baseline'],
            'status':row['outcome']['status'],'selected':selected,
            'irrelevant':[rid for rid in selected if rid not in oracle['relevant']],
            'missing':missing,'budget':v['budget'],'serialized_bytes':row['serialized_bytes'],
            'required_bytes':row['outcome']['required_bytes'],
            'occupancy':ratio(row['serialized_bytes'],v['budget']) if row['serialized_bytes'] is not None else None,
            'eligible_matches':row['outcome']['eligible_matches'],'candidates':row['outcome']['candidates'],
            'native_omissions':data['omissions'] if data else None}


def analyze(manifest, result):
    cases = {c['id']:c for c in manifest['cases']}
    scopes = subsets(manifest,result['rows'])
    summaries, extras = {}, {}
    for scope, rows in scopes.items():
        summaries[scope] = aggregate(rows)
        extras[scope] = {}
        for b in ('B0','B1','B2','B3'):
            selected = [r for r in rows if r['baseline']==b]
            applicable = [r for r in selected if r['score']['applicable']]
            emitted = [r for r in applicable if r['serialized_bytes'] is not None]
            ratios = [r['serialized_bytes']/cases[r['case']]['visible']['budget'] for r in emitted]
            extras[scope][b] = {'statuses':dict(sorted(Counter(r['outcome']['status'] for r in selected).items())),
                'overflow':ratio(sum(r['outcome']['status'] in ('overflow','required_overflow') for r in applicable),len(applicable)),
                'occupancy_macro':sum(ratios)/len(ratios) if ratios else None,
                'occupancy_micro':ratio(sum(r['serialized_bytes'] for r in emitted),sum(cases[r['case']]['visible']['budget'] for r in emitted)),
                'occupancy_defined_cases':len(emitted),'applicable_cases':len(applicable)}
    families = {}
    for family in sorted({c['family'] for c in manifest['cases']}):
        rows = [r for r in result['rows'] if r['family']==family]
        families[family] = {'split':rows[0]['split'],'summary':aggregate(rows),
                           'pairs':{b:{cases[r['case']]['difficulty']:r['score']['metrics'] for r in rows if r['baseline']==b}
                                    for b in ('B0','B1','B2','B3')}}
    return {'result_hash':result['hash'],'summaries':summaries,'extras':extras,'families':families,
            'failures':[failures(cases[r['case']],r,result['diagnostics'][r['case']]) for r in result['rows']]}


def timing_summary(result, observations):
    if (type(observations) is not dict or set(observations) != {'result_hash','cache','samples'}
            or observations['result_hash'] != result['hash']
            or observations['cache'] != 'post-ingestion, first and repeated calls; OS cache uncontrolled'):
        raise ArtifactError('timing provenance mismatch')
    rows = {(r['case'],r['baseline']):r for r in result['rows']}
    expected = {(c,b,i) for c,b in rows for i in range(2)}
    seen = set()
    try:
        for s in observations['samples']:
            if set(s) != {'case','baseline','repetition','latency_ns'}:
                raise ArtifactError('timing fields mismatch')
            key = (s['case'],s['baseline'],s['repetition'])
            if (type(s['repetition']) is not int or key not in expected or key in seen
                    or type(s['latency_ns']) is not int or s['latency_ns']<0):
                raise ArtifactError('invalid timing sample')
            seen.add(key)
        if seen != expected:
            raise ArtifactError('incomplete timing samples')
    except (KeyError,TypeError):
        raise ArtifactError('malformed timing samples') from None
    result_summary = {}
    for b in ('B0','B1','B2','B3'):
        values = sorted(s['latency_ns'] for s in observations['samples'] if s['baseline']==b and rows[(s['case'],b)]['score']['applicable'])
        result_summary[b] = {'samples':len(values),'median_ns':median(values) if values else None,
                             'p95_ns':values[math.ceil(.95*len(values))-1] if values else None}
    return result_summary


def summary_markdown(result, analysis, timings):
    lines = ['# P2B controlled offline campaign', '',
             'Agent task success, inference cost and provider cache behavior: NOT MEASURED.', '',
             'Macro means use defined cases only. Micro cells are exact n/d; 0/0 is undefined.', '',
             'Result hash: '+result['hash'], '']
    for scope, summary in analysis['summaries'].items():
        lines += ['## '+scope, '', '| Baseline | Metric | Macro | Micro n/d | Defined/applicable |',
                  '| --- | --- | --- | --- | --- |']
        for b, values in summary.items():
            for metric, value in values['metrics'].items():
                m = value['micro']
                lines.append(f"| {b} | {metric} | {value['macro']} | {m['numerator']}/{m['denominator']} | {value['defined_tasks']}/{value['applicable_tasks']} |")
        lines += ['', '| Baseline | Status counts | Overflow n/d | Occupancy macro | Occupancy bytes/budget | Defined/applicable |',
                  '| --- | --- | --- | --- | --- | --- |']
        for b, value in analysis['extras'][scope].items():
            o, m = value['overflow'], value['occupancy_micro']
            lines.append(f"| {b} | {value['statuses']} | {o['numerator']}/{o['denominator']} | {value['occupancy_macro']} | {m['numerator']}/{m['denominator']} | {value['occupancy_defined_cases']}/{value['applicable_cases']} |")
        lines += ['']
    lines += ['## Local timing', '', 'Applicable repetitions only; first/repeated post-ingestion calls; OS caches uncontrolled.', '',
              '| Baseline | Samples | Median ns | Nearest-rank p95 ns |', '| --- | --- | --- | --- |']
    for b, value in timings.items():
        lines.append(f"| {b} | {value['samples']} | {value['median_ns']} | {value['p95_ns']} |")
    lines += ['', 'Nine test families are independent analysis units; two horizons per family are paired conditions.',
              'B2 and B3 share lexical ranking. Native serialization overhead is not matched.',
              'Full paired metrics, per-case failure IDs and resource observations are in analysis.json.', '']
    return '\n'.join(lines)
