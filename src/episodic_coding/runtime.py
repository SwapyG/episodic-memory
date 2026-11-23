"""Bounded synthetic repository construction and fixed-fixture qualification."""

from hashlib import sha256
import os
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from . import CodingError
from .corpus import ROOT, encode, digest, require, read_json, audit, find, view
from .costs import Ledger, validate_ledger

WORKER = Path(__file__).with_name('worker.py')


def local_destination(path):
    path = Path(path).absolute()
    require(path.resolve().is_relative_to(ROOT) and path != ROOT, 'destination outside repository')
    require(not any(p.is_symlink() for p in (path,*path.parents)), 'symlink destination')
    require(path.parent.is_dir(), 'destination parent missing')
    require(not path.exists(), 'destination exists')
    return path


def git(repo, *args):
    env = {'PATH':os.defpath,'GIT_CONFIG_NOSYSTEM':'1','GIT_CONFIG_GLOBAL':os.devnull,
           'GIT_AUTHOR_NAME':'Synthetic Fixture','GIT_AUTHOR_EMAIL':'fixture@example.invalid',
           'GIT_COMMITTER_NAME':'Synthetic Fixture','GIT_COMMITTER_EMAIL':'fixture@example.invalid',
           'GIT_AUTHOR_DATE':'2000-01-01T00:00:00Z','GIT_COMMITTER_DATE':'2000-01-01T00:00:00Z',
           'LC_ALL':'C','GIT_TERMINAL_PROMPT':'0'}
    try:
        result = subprocess.run(['git','-c','core.hooksPath='+os.devnull,'-c','commit.gpgsign=false',
                                 '-c','core.autocrlf=false',*args],cwd=repo,env=env,
                                capture_output=True,timeout=5,check=True)
        require(len(result.stdout) <= 1024*1024, 'git output budget')
        return result.stdout.decode('utf-8').strip()
    except (OSError,subprocess.SubprocessError,UnicodeError):
        raise CodingError('local git operation failed') from None


def materialize(case, destination, ledger):
    """Only called with validated registered data. Never includes private test vectors."""
    path = local_destination(destination); path.mkdir()
    git(path,'init','--quiet','--initial-branch=fixture','--template=')
    for i,tree in enumerate(case['commits']):
        for name, text in tree.items():
            (path/name).write_text(text,encoding='utf-8')
            ledger.add('work','write',byte_count=len(text.encode()))
        git(path,'add','--','.')
        git(path,'commit','--quiet','-m',('Initialize library' if i==0 else 'Document maintenance'))
        ledger.add('work','git')
    revision = git(path,'rev-parse','HEAD')
    (path/'REQUEST.txt').write_text(case['request']+'\n',encoding='utf-8')
    ledger.add('work','write',byte_count=len((case['request']+'\n').encode()))
    if case['sources']:
        (path/'sources').mkdir()
        for name,text in case['sources'].items():
            (path/'sources'/name).write_text(text,encoding='utf-8')
            ledger.add('work','write',byte_count=len(text.encode()))
    return revision


def reacquire(case, ledger):
    value = dict(case['sources'])
    ledger.add('reconstruction','read',byte_count=len(encode(value)),outcome='ok' if value else 'unavailable')
    return value


def qualify(case, family, variant, ledger, *, clarification=None, candidate_tree=None):
    require(variant in family['programs'], 'unregistered candidate')
    if candidate_tree is not None and (set(candidate_tree) != set(case['commits'][-1])
            or any(candidate_tree.get(n) != v for n,v in case['commits'][-1].items() if n != 'module.py')
            or candidate_tree.get('module.py') != family['programs'][variant]):
        ledger.add('evaluation','oracle',outcome='failed')
        return {'status':'constraint_violation','code_completion':False,'checks':0}
    if case['missing_field'] is not None:
        success = clarification == {'field':case['missing_field']} and variant == 'unchanged'
        ledger.add('clarification','request',outcome='ok' if success else 'failed')
        return {'status':'clarification' if success else 'failed','code_completion':None,'checks':0}
    code = family['programs'][variant]
    # Dict insertion order is task data (scheduler); do not canonicalize requests.
    request = json.dumps({'code':code,'tests':family['tests']}, ensure_ascii=False,
                         separators=(',', ':'), allow_nan=False).encode('utf-8')
    require(len(request) <= 1024*1024, 'worker request budget')
    started = time.perf_counter_ns()
    try:
        result = subprocess.run([sys.executable,'-I',str(WORKER)],input=request,
                                capture_output=True,timeout=5,cwd=ROOT,env={'PATH':os.defpath})
    except subprocess.TimeoutExpired:
        ledger.add('evaluation','oracle',byte_count=len(request),outcome='timeout')
        return {'status':'timeout','code_completion':False,'checks':0}
    except OSError:
        ledger.add('evaluation','oracle',byte_count=len(request),outcome='invalid')
        raise CodingError('oracle process unavailable') from None
    try:
        require(result.returncode == 0 and len(result.stdout) <= 65536, 'invalid oracle verdict')
        verdict = json.loads(result.stdout)
        require(set(verdict) == {'format','checks','network_attempts'} and verdict['format']==1)
        require(verdict['network_attempts'] == 0)
        require(type(verdict['checks']) is list and len(verdict['checks']) == len(family['tests']))
        require(all(type(c) is dict and set(c)=={'functional','immutable'} and all(type(v) is bool for v in c.values()) for c in verdict['checks']))
    except (ValueError,TypeError,KeyError,CodingError):
        ledger.add('evaluation','oracle',byte_count=len(request),outcome='invalid')
        raise CodingError('invalid oracle verdict') from None
    success = all(c['functional'] and c['immutable'] for c in verdict['checks'])
    ledger.add('evaluation','oracle',byte_count=len(request)+len(result.stdout),outcome='ok' if success else 'failed')
    return {'status':'passed' if success else 'failed','code_completion':success,'checks':len(verdict['checks']),
            'functional_passes':sum(c['functional'] for c in verdict['checks']),
            'immutable_passes':sum(c['immutable'] for c in verdict['checks']),
            'wall_ns':time.perf_counter_ns()-started}


def smoke(case_ids, destination):
    corpus, registration = audit()
    require(type(case_ids) is list and 1 <= len(case_ids) <= 4 and len(set(case_ids)) == len(case_ids), 'smoke selection limit')
    pairs = [find(corpus,cid) for cid in case_ids]
    require(all(case['split'] in ('train','dev') for case,_ in pairs), 'held-out smoke forbidden')
    out = local_destination(destination); out.mkdir()
    observations = []; timings = []
    for case,family in pairs:
        ledger = Ledger()
        visible = view(case,formation=True)
        ledger.add('formation','copy',byte_count=len(encode(visible['observations'])))
        # Charge fixture formation only; no notebook or memory algorithm is simulated.
        with tempfile.TemporaryDirectory(prefix='.p2do-work-',dir=ROOT) as tmp:
            revision = materialize(case,Path(tmp)/'work',ledger)
            history = git(Path(tmp)/'work','log','--all','--format=%H','--patch')
            ledger.add('repository_search','git',byte_count=len(history.encode()))
            reacquire(case,ledger)
            results = {}
            if case['missing_field']:
                variants = ('unchanged','good')
            else:
                variants = ('unchanged','stale','bug','mutating','good')
            prior = None
            for variant in variants:
                if prior is not None:
                    ledger.add('retry','fixture',retry_of=prior)
                prior = ledger.add('work','fixture',byte_count=len(family['programs'][variant].encode()))
                result = qualify(case,family,variant,ledger,clarification={'field':'deployment_decision'})
                if 'wall_ns' in result:
                    timings.append({'case':case['id'],'variant':variant,'wall_ns':result.pop('wall_ns')})
                results[variant] = result
            observations.append({'case':case['id'],'revision':revision,'variants':results,'cost':ledger.export()})
    payload = {'version':1,'registration':registration,'kind':'fixture_qualification',
               'agent_success':'NOT_MEASURED','observations':observations}
    for name,value in (('results.json',payload),('timing.json',timings)):
        with (out/name).open('xb') as stream: stream.write(encode(value)+b'\n')
    complete = {'version':1,'registration':registration,'files':{name:sha256((out/name).read_bytes()).hexdigest() for name in ('results.json','timing.json')}}
    with (out/'complete.json').open('xb') as stream: stream.write(encode(complete)+b'\n')
    return verify(out)


def verify(directory):
    try:
        return _verify(directory)
    except (OSError, ValueError, TypeError, KeyError, RecursionError):
        raise CodingError('invalid completion artifact') from None


def _verify(directory):
    corpus, registration = audit()
    path = Path(directory).absolute()
    require(path.resolve().is_relative_to(ROOT) and not any(p.is_symlink() for p in (path,*path.parents)))
    complete = read_json(path/'complete.json'); require(set(complete)=={'version','registration','files'})
    require(complete['version']==1 and complete['registration']==registration)
    require(set(complete['files']) == {'results.json','timing.json'})
    for name,h in complete['files'].items():
        p = path/name
        require(not p.is_symlink() and p.stat().st_size <= 2*1024*1024)
        require(sha256(p.read_bytes()).hexdigest()==h, 'completion hash mismatch')
    payload = read_json(path/'results.json')
    require(set(payload)=={'version','registration','kind','agent_success','observations'})
    require(payload['version']==1 and payload['registration']==registration and payload['kind']=='fixture_qualification' and payload['agent_success']=='NOT_MEASURED')
    require(type(payload['observations']) is list and 1 <= len(payload['observations']) <= 4)
    seen=set(); expected_timing=set()
    for row in payload['observations']:
        require(set(row)=={'case','revision','variants','cost'} and row['case'] not in seen); seen.add(row['case'])
        case,family=find(corpus,row['case']); require(case['split']!='test')
        validate_ledger(row['cost'])
        expected = {'unchanged','good'} if case['missing_field'] else set(family['programs'])
        require(set(row['variants']) == expected)
        for name,result in row['variants'].items():
            if case['missing_field']:
                require(result=={'status':'clarification' if name=='unchanged' else 'failed','code_completion':None,'checks':0})
            else:
                require(set(result)=={'status','code_completion','checks','functional_passes','immutable_passes'})
                require(type(result['checks']) is int and result['checks']==len(family['tests']))
                require(all(type(result[k]) is int and 0 <= result[k] <= result['checks']
                            for k in ('functional_passes','immutable_passes')))
                passed = result['functional_passes']==result['checks'] and result['immutable_passes']==result['checks']
                require(result['code_completion'] is passed and result['status']==('passed' if passed else 'failed'))
                require(passed == (name=='good'), 'fixture qualification failed')
                expected_timing.add((row['case'],name))
    timings=read_json(path/'timing.json')
    require(type(timings) is list and len(timings)==len(expected_timing))
    require({(t['case'],t['variant']) for t in timings}==expected_timing)
    require(all(set(t)=={'case','variant','wall_ns'} and type(t['wall_ns']) is int and t['wall_ns']>=0 for t in timings))
    return {'cases':len(seen),'registration':registration,'result_hash':digest(payload),'files_verified':2,'agent_success':'NOT_MEASURED'}
