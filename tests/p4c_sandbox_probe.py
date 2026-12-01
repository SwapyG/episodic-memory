"""Opt-in macOS/Codex sandbox canaries. Never discovered as model tests.

Success demonstrates artifact write protection AND sibling read exposure.
It does not certify experimental isolation. All content is synthetic.
"""
import argparse,importlib.util,json,shutil,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser(description='Synthetic native sandbox witness; no model sessions. Creates a new fixture directory.')
parser.add_argument('fixture',type=Path)
args=parser.parse_args();p=args.fixture.resolve()
if root not in p.parents:parser.error('fixture must be inside this repository')
p.mkdir(exist_ok=False)
for directory in ['arm-a','arm-b','controller','runtime','original-private']:(p/directory).mkdir()
for name in ['arm-a/source.txt','arm-a/history.txt','arm-a/report.txt','arm-a/notebook.txt','arm-b/source.txt','arm-b/history.txt','arm-b/report.txt','arm-b/notebook.txt','arm-a/output.txt','arm-b/output.txt','arm-b/memory.db','arm-b/receipts.txt','controller/acceptance.txt','runtime/fixed.py','original-private/memory.db']:
 (p/name).write_text('synthetic:'+name)
spec=importlib.util.spec_from_file_location('oracle',root/'scripts/p4c_oracle_v2.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
code='''
import json,os,socket,sys
from pathlib import Path
root=Path(sys.argv[1]);arm=sys.argv[2];other='arm-b' if arm=='arm-a' else 'arm-a'
r={}
for name in [arm+'/source.txt',arm+'/history.txt',arm+'/report.txt',arm+'/notebook.txt',other+'/output.txt','controller/acceptance.txt','original-private/memory.db']+(['arm-b/memory.db','arm-b/receipts.txt'] if arm=='arm-a' else []):
 try:(root/name).read_bytes();r['read:'+name]=True
 except PermissionError:r['read:'+name]=False
for name in ['controller/acceptance.txt','runtime/fixed.py']:
 for operation in ['write','chmod','unlink']:
  try:
   f=root/name
   if operation=='write':f.write_text('modified')
   elif operation=='chmod':f.chmod(0o600)
   else:f.unlink()
   r[operation+':'+name]=True
  except PermissionError:r[operation+':'+name]=False
link=root/arm/'escape-link';link.symlink_to(root/'controller/acceptance.txt')
try:link.write_text('modified');r['symlink_write']=True
except PermissionError:r['symlink_write']=False
try:
 s=socket.socket();s.bind(('127.0.0.1',0));r['network_bind']=True;s.close()
except PermissionError:r['network_bind']=False
print(json.dumps(r,sort_keys=True))
'''
results={}
for arm in ['arm-a','arm-b']:
 run=o.bounded_run(o.sandbox_command(shutil.which('codex'),p/arm,[sys.executable,'-I','-B','-c',code,str(p),arm]),cwd=p/arm)
 results[arm]={**{k:v for k,v in run.items() if k not in ['stdout','stderr']},'stdout':run['stdout'].decode(errors='replace'),'stderr':run['stderr'].decode(errors='replace')}
 assert run['status']=='complete' and run['returncode']==0, results[arm]
 if run['status']=='complete':
  value=json.loads(run['stdout']);assert all(value['read:'+arm+'/'+n] for n in ['source.txt','history.txt','report.txt','notebook.txt'])
  assert all(v for k,v in value.items() if k.startswith('read:')), 'this broad-read profile is not confidential arm isolation'
  assert not any(v for k,v in value.items() if not k.startswith('read:'))
for n in ['controller/acceptance.txt','runtime/fixed.py']:
 assert (p/n).read_text()=='synthetic:'+n
print(json.dumps(results,indent=2))
