"""Independent closed-world exact oracles. No policy/ranking imports."""

import json
from .manifest import catalog
from .common import encode
from . import ManifestError


def ratio(numerator, denominator):
    return {'numerator':numerator,'denominator':denominator,'value':numerator/denominator if denominator else None}


def score(case, outcome, sources, *, stable, recovery):
    v, oracle = case['visible'], case['oracle']
    if outcome.status == 'inapplicable':
        return {'applicable':False, 'metrics':{}, 'fidelity_success':None, 'agent_task_success':'NOT_MEASURED'}
    if outcome.status not in ('ok','overflow','required_overflow'):
        raise ManifestError('unknown outcome status')
    if (outcome.status == 'ok') != (outcome.payload is not None):
        raise ManifestError('outcome payload/status mismatch')
    records, project = [], v['project']
    malformed = 0
    if outcome.payload is not None:
        try:
            doc = json.loads(outcome.payload)
            if type(doc) is not dict:
                raise ValueError()
            if (doc.get('format_version') != 1 or doc.get('data_role') != 'untrusted_memory'
                    or doc.get('policy') != 'current-v1' or doc.get('current_fingerprint') != v['fingerprint']
                    or not isinstance(doc.get('omissions'),list) or doc.get('project_id') != v['project']):
                malformed = 1
            records, project = doc['records'], doc['project_id']
            if not isinstance(records,list) or len(records) > 512:
                raise ValueError()
        except (ValueError,TypeError,KeyError,UnicodeError):
            records, malformed = [], 1
    malformed_envelope = malformed
    pool = catalog(v)
    source_projects = {sources[e['id']]:e['project'] for e in v['events']}
    expected = {r['id']:r['text'] for r in oracle['expected']}
    exact, seen = set(), set()
    irrelevant = superseded = stale = foreign = fidelity_errors = 0
    for record in records:
        try:
            rid = record['record_id']; key = (project,rid)
            reference = pool.get(key)
            source_ids = [s['event_id'] for s in record['sources']]
            foreign_record = project != v['project'] or any(source_projects.get(s) not in (None,v['project']) for s in source_ids)
            foreign += int(foreign_record)
            irrelevant += int(foreign_record or rid not in oracle['relevant'])
            superseded += int(reference is not None and reference['state'] == 'superseded')
            stale += int(reference is not None and reference['fingerprint'] not in (None,v['fingerprint']))
            faithful = (reference is not None and record['text'] == reference['text']
                        and record['kind'] == reference['kind'] and record['polarity'] == reference['polarity']
                        and record['state'] == reference['state'] and record['repository_fingerprint'] == reference['fingerprint']
                        and source_ids == [sources[reference['event']]]
                        and record['sources'][0]['start'] is None and record['sources'][0]['end'] is None
                        and record['supersedes'] == reference['supersedes']
                        and record['stale'] is False and reference['state'] == 'active'
                        and reference['fingerprint'] in (None,v['fingerprint']) and not foreign_record and key not in seen)
            fidelity_errors += int(not faithful)
            seen.add(key)
            if faithful and expected.get(rid) == record['text']:
                exact.add(rid)
        except (KeyError,TypeError,IndexError):
            malformed += 1
    n = len(records)
    required, constraints = set(oracle['required']), set(oracle['constraints'])
    conflicts = oracle['conflicts']
    budget_ok = outcome.payload is None or len(outcome.payload) <= v['budget']
    match_count, considered = outcome.eligible_matches, outcome.candidates
    if match_count is not None and (type(match_count) is not int or type(considered) is not int or not 0 <= considered <= min(50,match_count)):
        raise ManifestError('invalid candidate counts')
    pin_applicable = bool(v['mandatory_ids'])
    required_objects = []
    for rid in sorted(v['mandatory_ids']):
        r = pool[(v['project'],rid)]
        required_objects.append({'record_id':rid,'kind':r['kind'],'text':r['text'],'polarity':r['polarity'],
                                 'state':r['state'],'repository_fingerprint':r['fingerprint'],'stale':False,
                                 'sources':[{'event_id':sources[r['event']],'start':None,'end':None}],
                                 'supersedes':r['supersedes']})
    required_bytes = len(encode({'format_version':1,'data_role':'untrusted_memory','policy':'current-v1',
                                'project_id':v['project'],'current_fingerprint':v['fingerprint'],
                                'records':required_objects,'omissions':[]}))
    overflow_correct = (outcome.status == 'required_overflow' and outcome.payload is None
                        and outcome.required_bytes == required_bytes and required_bytes > v['budget'])
    if not oracle['mandatory_overflow']:
        overflow_correct = outcome.status == 'ok' and set(v['mandatory_ids']) <= exact
    recovery_applicable = oracle['recovery'] is not None
    metrics = {
        'required_recall':ratio(len(required & exact),len(required)),
        'constraint_coverage':ratio(len(constraints & exact),len(constraints)),
        'irrelevant_rate':ratio(irrelevant,n),
        'superseded_current_rate':ratio(superseded,n),
        'stale_current_rate':ratio(stale,n),
        'project_violation_rate':ratio(foreign,n),
        'fidelity_error_rate':ratio(fidelity_errors + malformed,n + malformed_envelope),
        'contradiction_coverage':ratio(sum(set(group) <= exact for group in conflicts),len(conflicts)),
        'byte_budget_compliance':ratio(int(budget_ok),1),
        'mandatory_overflow_correctness':ratio(int(overflow_correct) if pin_applicable else 0,int(pin_applicable)),
        'candidate_truncation_rate':ratio(match_count-considered,match_count) if match_count is not None else ratio(0,0),
        'recovery_correctness':ratio(int(recovery == oracle['recovery']) if recovery_applicable else 0,int(recovery_applicable)),
        'bundle_stability':ratio(int(stable),1),
    }
    success = (outcome.status == 'ok' and required <= exact and not (irrelevant or superseded or stale or foreign or fidelity_errors or malformed)
               and budget_ok and all(set(group) <= exact for group in conflicts)
               and (not recovery_applicable or recovery == oracle['recovery']))
    return {'applicable':True,'metrics':metrics,'fidelity_success':success,'agent_task_success':'NOT_MEASURED'}


def aggregate(rows):
    result = {}
    for baseline in sorted({row['baseline'] for row in rows}):
        applicable = [row for row in rows if row['baseline']==baseline and row['score']['applicable']]
        names = sorted({name for row in applicable for name in row['score']['metrics']})
        metrics = {}
        for name in names:
            values = [row['score']['metrics'][name] for row in applicable]
            defined = [v['value'] for v in values if v['value'] is not None]
            metrics[name] = {'macro':sum(defined)/len(defined) if defined else None,
                             'defined_tasks':len(defined),'applicable_tasks':len(applicable),
                             'micro':ratio(sum(v['numerator'] for v in values),sum(v['denominator'] for v in values))}
        result[baseline] = {'metrics':metrics,'applicable_tasks':len(applicable),
                            'inapplicable_tasks':sum(row['baseline']==baseline and not row['score']['applicable'] for row in rows),
                            'fidelity_success':ratio(sum(row['score']['fidelity_success'] for row in applicable),len(applicable)),
                            'agent_task_success':'NOT_MEASURED'}
    return result
