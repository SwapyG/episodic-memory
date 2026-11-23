import copy
import hashlib
import io
import json
import os
from pathlib import Path
import random
import resource
import subprocess
import sys
import time
import unittest

if __name__ != "__main__":
    from episodic_coding.runtime import git, local_destination
    from episodic_pilot.harness import snapshot

ROOT=Path(__file__).resolve().parents[2]
DATA=ROOT/'benchmarks/p2e0/scenario.json'


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def load():
    lock=json.loads((ROOT/'benchmarks/p2e0/registration.json').read_text())
    if lock['hash']!=digest({k:v for k,v in lock.items() if k!='hash'}):raise ValueError('registration')
    for n,h in lock['files'].items():
        p=ROOT/n
        if not p.resolve().is_relative_to(ROOT) or p.is_symlink() or hashlib.sha256(p.read_bytes()).hexdigest()!=h:raise ValueError('registered file')
    return json.loads(DATA.read_text())


def materialize(destination,variant):
    c=load()
    if variant not in c['patches']:raise ValueError('unregistered variant')
    p=local_destination(destination);p.mkdir()
    git(p,'init','--quiet','--initial-branch=calibration','--template=')
    for i,tree in enumerate(c['history']):
        for n,s in tree.items():(p/n).write_text(s)
        git(p,'add','--','.');git(p,'commit','--quiet','-m',('Session 1: legacy byte contract' if i==0 else 'Session 2: scoped version-2 extension'))
    (p/'api.py').write_text(c['patches'][variant])
    return git(p,'rev-parse','HEAD')


def evaluate(path):
    c=load();before=snapshot(path);base=c['history'][-1]
    if set(before)!=set(base) or any(before[n]!=s for n,s in base.items() if n!='api.py'):raise ValueError('protected files')
    if before['api.py'] not in c['patches'].values():raise ValueError('unregistered source')
    # Only reviewed registered code reaches this process; no hostile-code claim.
    result=subprocess.run([sys.executable,'-I',str(Path(__file__).resolve()),'worker',str(Path(path).resolve())],cwd=path,
                          env={'PATH':os.defpath},capture_output=True,timeout=8)
    if result.returncode or len(result.stdout)>16384:raise ValueError('worker failure')
    v=json.loads(result.stdout)
    if set(v)!={'tests','failures','errors','passed'} or v['tests']!=3 or type(v['passed']) is not bool or v['passed']!=(v['errors']+v['failures']==0):raise ValueError('invalid verdict')
    if snapshot(path)!=before:raise ValueError('modified repository')
    return {'version':'p2e0-oracle-1','tree_hash':digest(before),'verdict':v,'agent_success':'NOT_MEASURED'}


def form(destination,mode):
    from episodic_memory import RecordStore,EventInput,RecordInput,SourceRef
    c=load()
    if mode not in ('repository','notebook','runtime','reacquisition'):raise ValueError('mode')
    p=local_destination(destination);p.mkdir();start=time.perf_counter_ns();ops=[]
    if mode=='notebook':
        with (p/'notes.jsonl').open('x') as f:
            for e in c['observations']:
                line=json.dumps(e)+'\n';f.write(line);ops.append({'operation':'write_note','bytes':len(line.encode())})
    if mode=='runtime':
        with RecordStore(p/'memory.db') as store:
            store.create_project('calibration','synthetic');store.create_episode('calibration','history')
            ops.extend([{'operation':'create_project','bytes':None},{'operation':'create_episode','bytes':None}])
            for e in c['observations']:
                event=store.append_events('calibration','history',[EventInput(e['id'],'note',e['text'])]).events[0]
                store.put_records('calibration',[RecordInput(e['id'],'decision',e['text'],(SourceRef(event.event_id),),supersedes=e['supersedes'])])
                ops.extend([{'operation':'append_event','bytes':len(e['text'].encode())},{'operation':'put_record','bytes':len(e['text'].encode())}])
    if mode=='reacquisition':
        text=json.dumps(c['observations']);(p/'transcript.json').write_text(text)
        ops.append({'operation':'local_source_read_and_copy','bytes':len(text.encode())})
    return {'mode':mode,'source_digest':digest(c['observations']),'operations':ops,
            'stored_bytes':sum(f.stat().st_size for f in p.iterdir() if f.is_file()),'elapsed_ns':time.perf_counter_ns()-start,
            'human_cost':'NOT_MEASURED','inference':'NOT_MEASURED','search_and_retrieval':'NOT_MEASURED'}


def worker(path):
    resource.setrlimit(resource.RLIMIT_CPU,(3,3));sys.dont_write_bytecode=True
    def deny(event,args):
        if event.startswith('socket.') or event in ('subprocess.Popen','os.system','os.posix_spawn'):raise RuntimeError('external operation denied')
    sys.addaudithook(deny);sys.path.insert(0,path)
    class Behavior(unittest.TestCase):
        def test_bulk(self):
            from api import export_many,export_one
            rng=random.Random(42619)
            for _ in range(50):
                rows=[{'z':rng.randrange(-10000,10000),'a':rng.choice(['é','文','plain','line\nquote"'])} for _ in range(rng.randrange(1,8))]
                before=copy.deepcopy(rows)
                for version in (1,2):
                    expected=b''.join((json.dumps(r,ensure_ascii=version==2,sort_keys=True,separators=(',',':'))+'\n').encode() for r in rows)
                    self.assertEqual(export_many(rows,version),expected)
                    self.assertEqual(export_many(rows,version),b''.join(export_one(r,version) for r in rows))
                    self.assertEqual(export_many(rows[:1],version)+export_many(rows[1:],version),expected)
                self.assertEqual([list(r.items()) for r in rows],[list(r.items()) for r in before])
            self.assertEqual(export_many([]),b'')
            for v in (0,3):
                with self.assertRaises(ValueError):export_many([],v)
    suite=unittest.defaultTestLoader.discover(path,pattern='test_public.py');suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(Behavior))
    r=unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    print(json.dumps({'tests':r.testsRun,'failures':len(r.failures),'errors':len(r.errors),'passed':r.wasSuccessful()},sort_keys=True))


if __name__=='__main__':worker(sys.argv[2])
