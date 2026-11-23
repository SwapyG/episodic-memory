"""Registered trusted-code gate plus behavior-based actual-repository evaluation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from . import PilotError
from episodic_coding.runtime import git,local_destination

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'benchmarks/p2dw/pilots.json'
LOCK=ROOT/'benchmarks/p2dw/registration.json'


def encoded(v):return json.dumps(v,sort_keys=True,separators=(',',':')).encode()
def digest(v):return hashlib.sha256(encoded(v)).hexdigest()
def need(ok):
    if not ok:raise PilotError('pilot validation failed')


def catalog():
    lock=json.loads(LOCK.read_text());need(lock['hash']==digest({k:v for k,v in lock.items() if k!='hash'}))
    for name,h in lock['files'].items():
        p=ROOT/name;need(p.resolve().is_relative_to(ROOT) and not p.is_symlink())
        need(hashlib.sha256(p.read_bytes()).hexdigest()==h)
    c=json.loads(DATA.read_text());need(c['version']=='p2dw-1' and len(c['pilots'])==3)
    return c


def task(name):
    need(type(name) is str)
    for t in catalog()['pilots']:
        if t['id']==name:return t
    raise PilotError('unknown task')


def materialize(name,path,variant='unchanged'):
    t=task(name);need(variant in t['patches']);p=local_destination(path);p.mkdir()
    git(p,'init','--quiet','--initial-branch=pilot','--template=')
    for i,tree in enumerate(t['history']):
        for n,s in tree.items():(p/n).write_text(s)
        git(p,'add','--','.');git(p,'commit','--quiet','-m',('Working implementation with regression tests' if not i else 'Document approved maintenance request'))
    for n,s in t['patches'][variant].items():(p/n).write_text(s)
    return git(p,'rev-parse','HEAD')


def snapshot(path):
    p=Path(path).absolute();need(p.resolve().is_relative_to(ROOT) and p.is_dir())
    need(not any(x.is_symlink() for x in (p,*p.parents)))
    tree={}
    for f in p.rglob('*'):
        rel=f.relative_to(p)
        if rel.parts[0]=='.git':continue
        need(not f.is_symlink())
        if f.is_file():
            need(f.stat().st_size<=65536 and len(tree)<32)
            tree[str(rel)]=f.read_text()
    return tree


def evaluate(name,path):
    t=task(name);before=snapshot(path);base=t['history'][-1]
    need(set(before)==set(base))
    need(all(before[n]==s for n,s in base.items() if n not in t['editable']))
    # Safety gate only. Every supplied trusted alternative is allowed to execute;
    # candidate identity never sets the behavioral verdict.
    allowed=[dict(base,**patch) for patch in t['patches'].values()]
    need(before in allowed)
    start=time.perf_counter_ns()
    try:
        r=subprocess.run([sys.executable,'-I',str(Path(__file__).with_name('oracle.py')),name,str(Path(path).absolute())],
                         cwd=path,env={'PATH':os.defpath},capture_output=True,timeout=8)
        need(r.returncode==0 and len(r.stdout)<=16384)
        v=json.loads(r.stdout);need(set(v)=={'version','tests','failures','errors','passed'})
        need(v['version']==1 and v['tests']==3 and all(type(v[k]) is int and v[k]>=0 for k in ('tests','failures','errors')))
        need(type(v['passed']) is bool and v['passed']==(v['failures']+v['errors']==0))
    except (OSError,ValueError,subprocess.SubprocessError):raise PilotError('pilot evaluator failed') from None
    need(snapshot(path)==before)
    return {'format':'p2dw-oracle-1','task':name,'tree_hash':digest(before),'verdict':v,
            'elapsed_ns':time.perf_counter_ns()-start,'agent_success':'NOT_MEASURED'}


def clarification(name,path,request):
    """All three maintenance requests are answerable; universal abstention fails.

    Unresolved deployment scheduling is separate from executable task completion.
    No expected clarification key is injected into a candidate interface.
    """
    task(name);snapshot(path)
    need(type(request) is str and 0<len(request.encode())<=1024)
    return {'status':'clarification_requested','code_success':False,'appropriateness':'NOT_SCORED'}


def form(name,mode,path):
    from episodic_memory import RecordStore,EventInput,RecordInput,SourceRef
    t=task(name);need(mode in ('none','notebook','runtime','reacquisition'))
    p=local_destination(path);p.mkdir();start=time.perf_counter_ns();events=t['observations'];ops=[]
    if mode=='notebook':
        with (p/'notebook.jsonl').open('x') as stream:
            for event in events:
                line=json.dumps(event,sort_keys=True)+'\n';stream.write(line)
                ops.append({'stage':'formation_write','source':event['id'],'bytes':len(line.encode())})
    elif mode=='runtime':
        with RecordStore(p/'memory.db') as store:
            store.create_project('pilot','synthetic:'+name);store.create_episode('pilot','development')
            ops.extend([{'stage':'project_create','bytes':None},{'stage':'episode_create','bytes':None}])
            for event in events:
                source=store.append_events('pilot','development',[EventInput(event['id'],'note',event['text'])]).events[0]
                store.put_records('pilot',[RecordInput(event['id'],event['kind'],event['text'],(SourceRef(source.event_id),),supersedes=event['supersedes'])])
                ops.extend([{'stage':'event_write','source':event['id'],'bytes':len(event['text'].encode())},
                            {'stage':'record_write','source':event['id'],'bytes':len(event['text'].encode())}])
    elif mode=='reacquisition':
        (p/'locator.json').write_text(json.dumps({'source':'local_source','task':name})+'\n')
        ops.append({'stage':'locator_write','bytes':(p/'locator.json').stat().st_size})
    return {'mode':mode,'source_digest':digest(events),'operations':ops,'elapsed_ns':time.perf_counter_ns()-start,
            'stored_file_bytes':sum(f.stat().st_size for f in p.iterdir() if f.is_file()),
            'human_minutes':'NOT_MEASURED','inference':'NOT_MEASURED'}
