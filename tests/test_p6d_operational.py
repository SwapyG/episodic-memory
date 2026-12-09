"""Operational failures in owned disposable projects only."""
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import tomllib
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Operational(unittest.TestCase):
    def test_missing_launchers_do_not_modify_config(self):
        with tempfile.TemporaryDirectory(prefix='.p6d-negative-', dir=ROOT) as tmp:
            root = Path(tmp)
            config = root / 'config.toml'
            config.write_text('[unrelated]\nvalue = 1\n')
            original = config.read_bytes()
            for command in ([str(root/'missing-python'), 'serve'],
                            [sys.executable, str(root/'missing-launcher.py')]):
                with self.subTest(command=command):
                    try:
                        result = subprocess.run(command, capture_output=True, timeout=10)
                    except FileNotFoundError:
                        continue
                    self.assertNotEqual(result.returncode, 0)
            env = os.environ.copy()
            installed = env.pop('P6D_INSTALLED_PY', None)
            env.pop('PYTHONPATH', None)
            python = installed or sys.executable
            launcher = ['-m', 'episodic_memory_codex'] if installed else [str(ROOT/'scripts/codex_memory.py')]
            missing_root = subprocess.run([python, *launcher, 'setup', '--root', str(root/'missing')],
                env=env, capture_output=True, text=True, timeout=10)
            self.assertNotEqual(missing_root.returncode, 0)
            missing_store = subprocess.run([python, *launcher, 'call', '--root', str(root),
                '--tool', 'memory_status', '--arguments', '{}'], env=env, capture_output=True,
                text=True, timeout=10)
            self.assertNotEqual(missing_store.returncode, 0)
            self.assertNotIn('health', missing_store.stdout)
            self.assertEqual(config.read_bytes(), original)

    def test_kill_after_checkpoint_recovers_lease_and_state(self):
        with tempfile.TemporaryDirectory(prefix='.p6d-crash-', dir=ROOT) as tmp:
            root = Path(tmp)
            git_env = {'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM':'1',
                'GIT_CONFIG_GLOBAL':os.devnull, 'GIT_AUTHOR_NAME':'Fixture',
                'GIT_COMMITTER_NAME':'Fixture', 'GIT_AUTHOR_EMAIL':'f@example.invalid',
                'GIT_COMMITTER_EMAIL':'f@example.invalid'}
            def git(*args):
                subprocess.run(['git','-C',str(root),*args], env=git_env,
                               capture_output=True, check=True, timeout=15)
            git('init','--quiet','--template=')
            (root/'.gitignore').write_text('.local/\n.codex/\n')
            (root/'requirement.txt').write_text('Do not exceed 7 retries.\n')
            git('add','.gitignore','requirement.txt')
            git('commit','--quiet','-m','Synthetic fixture')
            env = os.environ.copy()
            installed = env.pop('P6D_INSTALLED_PY', None)
            env.pop('PYTHONPATH', None)
            env['PYTHONNOUSERSITE'] = '1'
            python = installed or sys.executable
            launch = ['-m','episodic_memory_codex'] if installed else [str(ROOT/'scripts/codex_memory.py')]
            setup = subprocess.run([python,*launch,'setup','--root',str(root),'--configure'],
                cwd='/private/tmp',env=env,capture_output=True,text=True,timeout=15)
            self.assertEqual(setup.returncode,0,setup.stderr)
            cfg = tomllib.loads((root/'.codex/config.toml').read_text())['mcp_servers']['episodic_memory']
            def start():
                p = subprocess.Popen([cfg['command'],*cfg['args']], cwd=cfg['cwd'],
                    env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
                self.addCleanup(cleanup,p)
                return p
            def cleanup(p):
                if p.poll() is None: p.kill()
                p.communicate(timeout=10)
            index=0
            def rpc(p,method,params):
                nonlocal index
                index+=1
                p.stdin.write((json.dumps({'jsonrpc':'2.0','id':index,'method':method,'params':params})+'\n').encode());p.stdin.flush()
                self.assertTrue(select.select([p.stdout],[],[],10)[0])
                result=json.loads(p.stdout.readline())
                self.assertEqual(result['id'],index)
                return result['result']
            def init(p):
                rpc(p,'initialize',{'protocolVersion':'2025-06-18','capabilities':{},
                    'clientInfo':{'name':'p6d','version':'1'}})
            def call(p,name,args):
                result=rpc(p,'tools/call',{'name':name,'arguments':args})
                self.assertFalse(result['isError'],result)
                return json.loads(result['content'][0]['text'])
            p=start();init(p)
            call(p,'memory_record',{'record_id':'rule','kind':'requirement','text':'Do not exceed 7 retries.',
                'source_ref':'synthetic:requirement.txt','reviewed':True})
            call(p,'memory_checkpoint',{'action':'save','task_id':'work','checkpoint_id':'cp1',
                'expected_generation':0,'record_ids':['rule'],'pending_steps':['review'],
                'state':{'step':'ready'},'reviewed':True})
            p.kill()
            p.wait(timeout=10)
            self.assertNotEqual(p.returncode,0)
            p=start();init(p)
            self.assertEqual(call(p,'memory_status',{})['health'],'checked')
            self.assertEqual(call(p,'memory_search',{'query':'retries'})['active_context']['records'][0]['record_id'],'rule')
            self.assertEqual(call(p,'memory_checkpoint',{'action':'resume','task_id':'work'})['state'],{'step':'ready'})
            p.stdin.close();p.stdin=None
            p.communicate(timeout=10)
            self.assertEqual(p.returncode,0)
