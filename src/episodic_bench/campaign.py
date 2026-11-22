"""Explicit P2B orchestration extension; frozen P2A policies/scorer are reused."""

import argparse
import csv
from dataclasses import asdict, dataclass
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from episodic_memory import CheckpointStore, MemoryRuntimeError
from episodic_memory.records import _literal_query
from . import ArtifactError, BASELINES, BenchmarkError
from .common import digest, encode
from .manifest import validate
from .metrics import aggregate, score
from .policies import VisibleCase, Outcome, execute, prepare
from .runner import ROOT, destination, environment, load, source_map, verify_freeze, write_new
from .campaign_analysis import analyze, timing_summary, summary_markdown

CAMPAIGN_VERSION = 'p2b-1'
BASELINE = '090d11d8f1dd884b62c6667188f9d85ad3fb1a62'
LOCK = ROOT/'benchmarks/p2b_campaign.json'


@dataclass(frozen=True)
class CampaignConfiguration:
    case_ids: tuple[str, ...]
    baselines: tuple[str, ...] = ('B0','B1','B2','B3')
    repetitions: int = 2
    seed: int = 0


def audit(manifest):
    validate(manifest)
    parent = verify_freeze(manifest)
    lock = load(LOCK)
    required = {'version','baseline','parent_protocol_hash','dataset_hash','case_ids','baselines','repetitions','seed','files','hash'}
    if (type(lock) is not dict or set(lock) != required
            or lock['hash'] != digest({k:v for k,v in lock.items() if k != 'hash'})
            or lock['version'] != CAMPAIGN_VERSION or lock['baseline'] != BASELINE
            or lock['parent_protocol_hash'] != parent or lock['dataset_hash'] != manifest['hash']
            or lock['baselines'] != BASELINES or type(lock['repetitions']) is not int or lock['repetitions'] != 2
            or type(lock['seed']) is not int or lock['seed'] != 0
            or lock['case_ids'] != sorted(c['id'] for c in manifest['cases'])
            or len(lock['case_ids']) != 32):
        raise ArtifactError('campaign registration mismatch')
    if {s:sum(c['split']==s for c in manifest['cases']) for s in ('train','dev','test')} != {'train':6,'dev':8,'test':18}:
        raise ArtifactError('campaign split mismatch')
    families = {c['family'] for c in manifest['cases']}
    if len(families) != 16 or any(sum(c['family']==f for c in manifest['cases']) != 2 for f in families):
        raise ArtifactError('campaign family mismatch')
    expected_files = {'src/episodic_bench/campaign.py','src/episodic_bench/campaign_analysis.py',
                      'tests/test_campaign.py','docs/P2B_CAMPAIGN.md'}
    if type(lock['files']) is not dict or set(lock['files']) != expected_files:
        raise ArtifactError('campaign file set mismatch')
    for name, expected in lock['files'].items():
        if sha256((ROOT/name).read_bytes()).hexdigest() != expected:
            raise ArtifactError('campaign implementation or plan changed')
    return lock


def ranked_ids(store, visible):
    """Bounded post-selection diagnostic, never a policy input."""
    literal = _literal_query(visible['query'], store.config.max_query_bytes)
    ids = [] if not literal else [r[0] for r in store._connection.execute("""
        SELECT r.record_id, bm25(record_fts) AS score FROM record_fts
        JOIN records r ON r.rowid=record_fts.rowid
        WHERE record_fts MATCH ? AND r.project_id=? AND r.state='active'
        AND (r.repository_fingerprint IS NULL OR r.repository_fingerprint=?)
        ORDER BY score ASC, r.record_id COLLATE BINARY ASC LIMIT 513""",
        (literal,visible['project'],visible['fingerprint'])).fetchall()]
    actual = [m.record.record_id for m in store.retrieve(visible['project'],visible['query'],current_fingerprint=visible['fingerprint'])]
    if len(ids)>512 or ids[:50] != actual:
        raise ArtifactError('diagnostic ranking disagrees with frozen retrieval')
    return ids


def run(manifest):
    lock = audit(manifest)
    config = CampaignConfiguration(tuple(lock["case_ids"]))
    protocol_hash = lock["parent_protocol_hash"]
    provenance = environment()
    rows, timings, diagnostics = [], [], {}
    cases = {c['id']:c for c in manifest['cases']}
    with tempfile.TemporaryDirectory(prefix='.p2b-test-',dir=ROOT) as directory:
        for case_id in config.case_ids:
            case = cases[case_id]
            visible = VisibleCase(encode(case['visible']))
            path = Path(directory)/(case_id+'.db')
            sources = prepare(path, visible)
            if sources != source_map(case['visible']):
                raise ArtifactError('fixture identity construction changed')
            recovered = None
            if case['visible']['recovery'] is not None:
                v = case['visible']
                completed = subprocess.run([sys.executable,'-m','episodic_bench.recover',str(path),v['project'],
                                           v['recovery']['episode'],v['fingerprint']],cwd=ROOT,capture_output=True,text=True,timeout=15)
                if completed.returncode != 0:
                    raise ArtifactError('recovery worker failed')
                recovered = json.loads(completed.stdout)
            with CheckpointStore(path) as store:
                # Counterbalance deterministic baseline order by case seed; no result-driven ordering.
                order = list(config.baselines)
                offset = case['seed'] % len(order)
                order = order[offset:]+order[:offset]
                for baseline in order:
                    predictions = []
                    for repetition in range(config.repetitions):
                        start = time.perf_counter_ns()
                        prediction = execute(store,visible,baseline)
                        elapsed = time.perf_counter_ns()-start
                        predictions.append(prediction)
                        timings.append({'case':case_id,'baseline':baseline,'repetition':repetition,'latency_ns':elapsed})
                    first = predictions[0]
                    stable = all(p == first for p in predictions)
                    scored = score(case,first,sources,stable=stable,recovery=recovered)
                    rows.append({'case':case_id,'family':case['family'],'split':case['split'],'seed':case['seed'],
                                 'baseline':baseline,'baseline_version':BASELINES[baseline],
                                 'outcome':dict(asdict(first),payload=first.payload.decode('utf-8') if first.payload is not None else None),
                                 'serialized_bytes':len(first.payload) if first.payload is not None else None,
                                 'stable':stable,'recovery':recovered,'score':scored})
                diagnostics[case_id] = ranked_ids(store, case['visible'])
    rows.sort(key=lambda row:(row['case'],row['baseline']))
    result = {'version':CAMPAIGN_VERSION,'campaign_hash':lock['hash'],'diagnostics':diagnostics,'protocol_hash':protocol_hash,'dataset_hash':manifest['hash'],
              'configuration':asdict(config),'environment':provenance,'rows':rows,'summary':aggregate(rows),
              'agent_task_success':'NOT_MEASURED'}
    result['hash'] = digest(result)
    return result, {'result_hash':result['hash'],'cache':'post-ingestion, first and repeated calls; OS cache uncontrolled','samples':timings}


def rescore(manifest, result):
    """Recompute frozen scores without invoking baseline selection."""
    lock = audit(manifest)
    try:
        fields = {'version','campaign_hash','diagnostics','protocol_hash','dataset_hash','configuration',
                  'environment','rows','summary','agent_task_success','hash'}
        if (type(result) is not dict or set(result) != fields or result['version'] != CAMPAIGN_VERSION
                or result['campaign_hash'] != lock['hash'] or result['protocol_hash'] != lock['parent_protocol_hash']
                or result['dataset_hash'] != manifest['hash'] or result['agent_task_success'] != 'NOT_MEASURED'
                or result['hash'] != digest({k:v for k,v in result.items() if k!='hash'})
                or encode(result['configuration']) != encode(asdict(CampaignConfiguration(tuple(lock['case_ids']))))):
            raise ArtifactError('campaign result provenance mismatch')
        cases = {c['id']:c for c in manifest['cases']}
        pairs = [(r['case'],r['baseline']) for r in result['rows']]
        if len(pairs)!=128 or len(set(pairs))!=128 or set(pairs)!={(c,b) for c in cases for b in BASELINES}:
            raise ArtifactError('campaign row coverage mismatch')
        if set(result['diagnostics']) != set(cases):
            raise ArtifactError('diagnostic coverage mismatch')
        from .manifest import catalog
        for cid, ranked in result['diagnostics'].items():
            v = cases[cid]['visible']
            eligible = {rid for (project,rid),r in catalog(v).items()
                        if project==v['project'] and r['state']=='active' and r['fingerprint'] in (None,v['fingerprint'])}
            if type(ranked) is not list or len(ranked)>512 or len(set(ranked))!=len(ranked) or not set(ranked)<=eligible:
                raise ArtifactError('invalid diagnostic record IDs')
        for row in result['rows']:
            case = cases[row['case']]
            if set(row) != {'case','family','split','seed','baseline','baseline_version','outcome','serialized_bytes','stable','recovery','score'}:
                raise ArtifactError('result row fields mismatch')
            if (row['family'],row['split'],row['seed']) != (case['family'],case['split'],case['seed']) or type(row['stable']) is not bool:
                raise ArtifactError('case metadata mismatch')
            values = dict(row['outcome'])
            if values['payload'] is not None:
                values['payload'] = values['payload'].encode('utf-8')
            outcome = Outcome(**values)
            if row['baseline_version'] != BASELINES[row['baseline']] or row['serialized_bytes'] != (len(outcome.payload) if outcome.payload is not None else None):
                raise ArtifactError('baseline or byte metadata mismatch')
            if (outcome.status=='inapplicable') != (row['baseline'] not in case['baselines']):
                raise ArtifactError('inapplicability mismatch')
            if row['baseline'] in ('B2','B3') and outcome.status!='inapplicable':
                matches = len(result['diagnostics'][row['case']])
                if (outcome.eligible_matches,outcome.candidates) != (matches,min(50,matches)):
                    raise ArtifactError('candidate diagnostics mismatch')
            elif outcome.eligible_matches is not None or outcome.candidates is not None:
                raise ArtifactError('inapplicable candidate diagnostics')
            independently_scored = score(case,outcome,source_map(case['visible']),stable=row['stable'],recovery=row['recovery'])
            if encode(row['score']) != encode(independently_scored):
                raise ArtifactError('independent score mismatch')
        if encode(result['summary']) != encode(aggregate(result['rows'])):
            raise ArtifactError('aggregate mismatch')
    except (KeyError,TypeError,ValueError,AttributeError):
        raise ArtifactError('malformed campaign result') from None
    return result['summary']


def metrics_csv(result):
    stream = io.StringIO(newline='')
    writer = csv.writer(stream,lineterminator='\n')
    writer.writerow(['case','baseline','status','metric','numerator','denominator','value'])
    for row in result['rows']:
        if not row['score']['metrics']:
            writer.writerow([row['case'],row['baseline'],row['outcome']['status'],'NA','','',''])
        for name, value in sorted(row['score']['metrics'].items()):
            writer.writerow([row['case'],row['baseline'],row['outcome']['status'],name,value['numerator'],value['denominator'],
                             '' if value['value'] is None else value['value']])
    return stream.getvalue()


def export(directory, manifest, result, observations):
    rescore(manifest,result)
    analysis = analyze(manifest,result)
    timings = timing_summary(result,observations)
    directory = destination(directory)
    try:
        directory.mkdir()
        write_new(directory/'results.json',result)
        write_new(directory/'observations.json',observations)
        write_new(directory/'analysis.json',analysis)
        for name, content in [('metrics.csv',metrics_csv(result)),('SUMMARY.md',summary_markdown(result,analysis,timings))]:
            with (directory/name).open('x',encoding='utf-8',newline='') as stream:
                stream.write(content)
        write_new(directory/'complete.json',{'result_hash':result['hash'],'files':{
            p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}})
    except OSError:
        raise ArtifactError('output exists or cannot be written') from None


def verify(directory, manifest):
    directory = destination(directory)
    completion = load(directory/'complete.json')
    names = {'results.json','observations.json','analysis.json','metrics.csv','SUMMARY.md'}
    if (type(completion) is not dict or set(completion)!={'result_hash','files'}
            or type(completion['files']) is not dict or set(completion['files'])!=names
            or {p.name for p in directory.iterdir()} != names|{'complete.json'}):
        raise ArtifactError('completion file set mismatch')
    for name, expected in completion['files'].items():
        path = destination(directory/name)
        if sha256(path.read_bytes()).hexdigest()!=expected:
            raise ArtifactError('completion hash mismatch')
    result = load(directory/'results.json')
    rescore(manifest,result)
    if result['hash']!=completion['result_hash']:
        raise ArtifactError('completion result mismatch')
    analysis = analyze(manifest,result)
    timings = timing_summary(result,load(directory/'observations.json'))
    if (encode(analysis)!=encode(load(directory/'analysis.json'))
            or (directory/'metrics.csv').read_text()!=metrics_csv(result)
            or (directory/'SUMMARY.md').read_text()!=summary_markdown(result,analysis,timings)):
        raise ArtifactError('derived artifact mismatch')
    return {'result_hash':result['hash'],'rows':len(result['rows']),'files_verified':len(names),
            'independent_rescore':True,'timing_samples':256}


def main(argv=None):
    def deny(event,args):
        if event.startswith('socket.'):
            raise ArtifactError('network use is prohibited')
    sys.addaudithook(deny)
    parser = argparse.ArgumentParser(description='Explicit fixed 32-case offline P2B campaign')
    parser.add_argument('command',choices=('audit','run','verify'))
    parser.add_argument('--manifest',required=True)
    parser.add_argument('--out')
    args = parser.parse_args(argv)
    try:
        manifest = load(args.manifest)
        lock = audit(manifest)
        if args.command=='audit':
            print(json.dumps({'campaign_hash':lock['hash'],'cases':32,'parent_protocol_hash':lock['parent_protocol_hash']}))
        else:
            if args.out is None:
                parser.error('--out is required for run/verify')
            out = destination(args.out)
            if args.command=='run':
                if out.exists():
                    raise ArtifactError('output already exists')
                result, observations = run(manifest)
                export(out,manifest,result,observations)
            print(json.dumps(verify(out,manifest),sort_keys=True))
        return 0
    except BenchmarkError as error:
        print(type(error).__name__+': '+str(error),file=sys.stderr)
        return 5
    except (OSError,ValueError,TypeError,KeyError,MemoryRuntimeError,subprocess.SubprocessError):
        print('ArtifactError: malformed input or local I/O failure',file=sys.stderr)
        return 5


if __name__=='__main__':
    raise SystemExit(main())
