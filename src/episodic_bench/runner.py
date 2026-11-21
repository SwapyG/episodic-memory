"""Small offline smoke runner and result artifacts; held-out execution is locked."""

import csv
from dataclasses import dataclass, asdict
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import platform
import sqlite3
import subprocess
import sys
import tempfile
import time
from uuid import UUID

from episodic_memory import CheckpointStore
from . import ArtifactError, BASELINES, ConfigurationError, VERSION
from .common import digest, encode
from .manifest import validate
from .metrics import aggregate, score
from .policies import VisibleCase, Outcome, execute, prepare

ROOT = Path(__file__).resolve().parents[2]


def load(path):
    try:
        path = Path(path).absolute()
        if not path.resolve().is_relative_to(ROOT):
            raise ArtifactError('input must be inside this repository')
        with path.open('rb') as stream:
            raw = stream.read(8*1024*1024+1)
        if len(raw) > 8*1024*1024:
            raise ArtifactError('artifact exceeds size limit')
        return json.loads(raw)
    except (OSError, ValueError, RecursionError):
        raise ArtifactError('cannot read JSON artifact') from None


def destination(path):
    path = Path(path).absolute()
    if not path.resolve().is_relative_to(ROOT) or any(part.is_symlink() for part in (path,*path.parents)):
        raise ArtifactError('output must be an ordinary path inside this repository')
    if not path.parent.is_dir():
        raise ArtifactError('output parent must exist')
    return path


def write_new(path, value):
    path = destination(path)
    try:
        with path.open('xb') as stream:
            stream.write(encode(value)+b'\n')
    except OSError:
        raise ArtifactError('output exists or cannot be written') from None


def verify_freeze(manifest):
    lock = load(ROOT/'benchmarks/protocol.json')
    if type(lock) is not dict or set(lock) != {'hash','version','dataset_hash','baselines','limits','files'} or type(lock.get('files')) is not dict:
        raise ArtifactError('invalid protocol structure')
    if lock.get('hash') != digest({k:v for k,v in lock.items() if k != 'hash'}):
        raise ArtifactError('protocol hash mismatch')
    if lock['dataset_hash'] != manifest['hash'] or lock['version'] != VERSION or lock['baselines'] != BASELINES:
        raise ArtifactError('dataset/protocol mismatch')
    for name, expected in lock['files'].items():
        path = ROOT/name
        if not path.resolve().is_relative_to(ROOT) or not path.is_file() or sha256(path.read_bytes()).hexdigest() != expected:
            raise ArtifactError('frozen implementation or specification changed')
    return lock['hash']


@dataclass(frozen=True, slots=True)
class Configuration:
    case_ids: tuple[str, ...]
    baselines: tuple[str, ...] = ('B0','B1','B2','B3')
    split: str = 'dev'
    repetitions: int = 2
    seed: int = 0

    def validate(self, manifest):
        if (type(self.case_ids) is not tuple or not 1 <= len(self.case_ids) <= 4
                or any(type(value) is not str for value in self.case_ids) or len(set(self.case_ids)) != len(self.case_ids)
                or type(self.baselines) is not tuple or not self.baselines or any(type(value) is not str for value in self.baselines)
                or len(set(self.baselines)) != len(self.baselines)
                or any(value not in BASELINES for value in self.baselines)
                or self.split not in ('train','dev') or type(self.repetitions) is not int or self.repetitions != 2
                or type(self.seed) is not int or self.seed != 0):
            raise ConfigurationError('invalid configuration or unauthorized held-out/campaign execution')
        cases = {c['id']:c for c in manifest['cases']}
        if any(key not in cases or cases[key]['split'] != self.split for key in self.case_ids):
            raise ConfigurationError('case selection disagrees with allowed split')


def environment():
    revision = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    dirty = bool(subprocess.check_output(['git','status','--porcelain'],cwd=ROOT,text=True))
    names = subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],cwd=ROOT,text=True).splitlines()
    tree = {name:sha256((ROOT/name).read_bytes()).hexdigest() for name in names if (ROOT/name).is_file()
            and (name.startswith(('src/','tests/','docs/','benchmarks/')) or name in ('README.md','AGENTS.md','.gitignore','pyproject.toml'))}
    return {'git_revision':revision,'git_dirty':dirty,'worktree_hash':digest(tree),
            'python':platform.python_version(),'sqlite':sqlite3.sqlite_version,
            'platform':platform.platform(),'architecture':platform.machine(),'logical_cpus':os.cpu_count()}


def source_map(visible):
    seed = encode(visible)
    return {e['id']:UUID(bytes=sha256(seed+str(i).encode()).digest()[:16]).hex for i,e in enumerate(visible['events'])}


def run(manifest, config):
    validate(manifest); config.validate(manifest)
    protocol_hash = verify_freeze(manifest)
    provenance = environment()
    rows, timings = [], []
    cases = {c['id']:c for c in manifest['cases']}
    with tempfile.TemporaryDirectory(prefix='.p2a-test-',dir=ROOT) as directory:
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
    rows.sort(key=lambda row:(row['case'],row['baseline']))
    result = {'version':VERSION,'protocol_hash':protocol_hash,'dataset_hash':manifest['hash'],
              'configuration':asdict(config),'environment':provenance,'rows':rows,'summary':aggregate(rows),
              'agent_task_success':'NOT_MEASURED'}
    result['hash'] = digest(result)
    return result, {'result_hash':result['hash'],'cache':'post-ingestion, first and repeated calls; OS cache uncontrolled','samples':timings}


def rescore(manifest, result):
    validate(manifest)
    protocol_hash = verify_freeze(manifest)
    if (type(result) is not dict or set(result) != {'version','protocol_hash','dataset_hash','configuration','environment','rows','summary','agent_task_success','hash'}
            or result.get('version') != VERSION or result.get('agent_task_success') != 'NOT_MEASURED'):
        raise ArtifactError('invalid result format')
    if result.get('hash') != digest({k:v for k,v in result.items() if k != 'hash'}) or result.get('dataset_hash') != manifest['hash'] or result.get('protocol_hash') != protocol_hash:
        raise ArtifactError('result hash or provenance mismatch')
    try:
        values = result['configuration']
        if set(values) != {'case_ids','baselines','split','repetitions','seed'}:
            raise ArtifactError('invalid stored configuration')
        config = Configuration(tuple(values['case_ids']),tuple(values['baselines']),values['split'],values['repetitions'],values['seed'])
        config.validate(manifest)
        cases = {c['id']:c for c in manifest['cases']}
        pairs = [(row['case'],row['baseline']) for row in result['rows']]
        if len(set(pairs)) != len(pairs) or set(pairs) != {(c,b) for c in config.case_ids for b in config.baselines}:
            raise ArtifactError('incomplete or duplicate result rows')
        for row in result['rows']:
            case = cases[row['case']]
            if (row['family'],row['split'],row['seed']) != (case['family'],case['split'],case['seed']) or type(row['stable']) is not bool:
                raise ArtifactError('case metadata mismatch')
            values = dict(row['outcome'])
            if values['payload'] is not None:
                values['payload'] = values['payload'].encode('utf-8')
            outcome = Outcome(**values)
            if row['baseline_version'] != BASELINES[row['baseline']] or row['serialized_bytes'] != (len(outcome.payload) if outcome.payload is not None else None):
                raise ArtifactError('result metadata mismatch')
            if (outcome.status == 'inapplicable') != (row['baseline'] not in case['baselines']):
                raise ArtifactError('inapplicability mismatch')
            if row['score'] != score(case,outcome,source_map(case['visible']),stable=row['stable'],recovery=row['recovery']):
                raise ArtifactError('stored score differs from independent rescore')
        if result['summary'] != aggregate(result['rows']):
            raise ArtifactError('summary mismatch')
    except (KeyError,TypeError,ValueError):
        raise ArtifactError('malformed result artifact') from None
    return result['summary']


def export(directory, result, observations):
    directory = destination(directory)
    try:
        directory.mkdir()  # Never replace an old experiment, even an incomplete one.
    except OSError:
        raise ArtifactError('result directory exists or cannot be created') from None
    write_new(directory/'results.json',result)
    write_new(directory/'observations.json',observations)
    stream = io.StringIO(newline='')
    writer = csv.writer(stream)
    writer.writerow(['case','baseline','status','metric','numerator','denominator','value'])
    for row in result['rows']:
        metrics = row['score']['metrics']
        if not metrics:
            writer.writerow([row['case'],row['baseline'],row['outcome']['status'],'NA','','',''])
        for name,value in sorted(metrics.items()):
            writer.writerow([row['case'],row['baseline'],row['outcome']['status'],name,value['numerator'],value['denominator'],
                             '' if value['value'] is None else value['value']])
    (directory/'metrics.csv').write_text(stream.getvalue(),encoding='utf-8')
    summary = '# Offline synthetic smoke result\n\n'
    summary += 'Result hash: '+result['hash']+'\n\nDataset hash: '+result['dataset_hash']+'\n\n'
    summary += 'Agent task success: NOT MEASURED. No full comparative campaign was run.\n\n'
    for baseline,values in result['summary'].items():
        summary += f"- {baseline}: {values['applicable_tasks']} applicable cases; {values['inapplicable_tasks']} inapplicable.\n"
    summary += '\n| Baseline | Metric | Macro | Micro (n/d) | Defined tasks |\n| --- | --- | --- | --- | --- |\n'
    for baseline,values in result['summary'].items():
        for name,value in values['metrics'].items():
            micro = value['micro']
            summary += f"| {baseline} | {name} | {value['macro']} | {micro['numerator']}/{micro['denominator']} | {value['defined_tasks']}/{value['applicable_tasks']} |\n"
    summary += '\nGit revision: '+result['environment']['git_revision']+'; dirty='+str(result['environment']['git_dirty'])+'\n'
    summary += '\nProtocol hash: '+result['protocol_hash']+'\n'
    summary += '\nMetric formulas and limitations: docs/P2A_ORACLE_AND_METRICS.md. Latencies are in observations.json and excluded from deterministic result hashes.\n'
    (directory/'SUMMARY.md').write_text(summary,encoding='utf-8')
    write_new(directory/'complete.json',{'result_hash':result['hash'],'files':{
        p.name:sha256(p.read_bytes()).hexdigest() for p in sorted(directory.iterdir())}})
