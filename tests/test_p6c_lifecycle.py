"""Two-mode synthetic MCP continuation. Never targets an existing project."""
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


class Lifecycle(unittest.TestCase):
    def test_configured_server_restart_and_stale_state(self):
        with tempfile.TemporaryDirectory(prefix='.p6c-fixture-', dir=ROOT) as temp:
            root = Path(temp)
            git_env = {'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1',
                       'GIT_CONFIG_GLOBAL': os.devnull, 'GIT_AUTHOR_NAME': 'Fixture',
                       'GIT_COMMITTER_NAME': 'Fixture',
                       'GIT_AUTHOR_EMAIL': 'fixture@example.invalid',
                       'GIT_COMMITTER_EMAIL': 'fixture@example.invalid'}
            def git(*args):
                return subprocess.run(['git', '-C', str(root), *args], env=git_env,
                    capture_output=True, timeout=15, check=True)
            git('init', '--quiet', '--template=')
            source = root / 'requirement.txt'
            source.write_text('Do not exceed 30 retries.\n')
            (root / '.gitignore').write_text('.local/\n.codex/\n')
            git('add', 'requirement.txt', '.gitignore')
            git('commit', '--quiet', '-m', 'Synthetic starting state')

            installed = os.environ.get('P6C_INSTALLED_PY')
            python = installed or sys.executable
            env = os.environ.copy()
            env.pop('P6C_INSTALLED_PY', None)
            env.pop('PYTHONPATH', None)
            env['PYTHONNOUSERSITE'] = '1'
            launcher = ['-m', 'episodic_memory_codex'] if installed else [str(ROOT / 'scripts/codex_memory.py')]
            setup = subprocess.run([python, *launcher, 'setup', '--root', str(root), '--configure'],
                cwd='/private/tmp', env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(setup.returncode, 0, setup.stderr)
            cfg_path = root / '.codex/config.toml'
            cfg_before = cfg_path.read_bytes()
            cfg = tomllib.loads(cfg_before.decode())['mcp_servers']['episodic_memory']
            self.assertEqual(cfg['command'], python)
            self.assertEqual(cfg['args'][:2] if installed else cfg['args'][:1],
                ['-m', 'episodic_memory_codex.launcher'] if installed else [str(ROOT / 'scripts/codex_memory.py')])
            duplicate = subprocess.run([python, *launcher, 'setup', '--root', str(root), '--configure'],
                cwd='/private/tmp', env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(duplicate.returncode, 2)
            self.assertEqual(cfg_path.read_bytes(), cfg_before)

            def start():
                p = subprocess.Popen([cfg['command'], *cfg['args']], cwd=cfg['cwd'],
                    env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                self.addCleanup(stop, p)
                return p
            def stop(p):
                if p.poll() is None:
                    p.stdin.close()
                    p.stdin = None
                    p.communicate(timeout=10)
                self.assertEqual(p.returncode, 0)
            counter = 0
            def rpc(p, method, params):
                nonlocal counter
                counter += 1
                p.stdin.write((json.dumps({'jsonrpc':'2.0','id':counter,'method':method,'params':params})+'\n').encode())
                p.stdin.flush()
                self.assertTrue(select.select([p.stdout], [], [], 10)[0], 'server response timed out')
                reply = json.loads(p.stdout.readline())
                self.assertEqual(reply['id'], counter)
                return reply['result']
            def init(p):
                rpc(p, 'initialize', {'protocolVersion':'2025-06-18','capabilities':{},
                    'clientInfo':{'name':'p6c','version':'1'}})
                names = {x['name'] for x in rpc(p, 'tools/list', {})['tools']}
                self.assertEqual(names, {'memory_status','memory_record','memory_supersede',
                    'memory_search','memory_checkpoint','memory_inventory','memory_inspect'})
            def call(p, name, args, error=False):
                answer = rpc(p, 'tools/call', {'name':name,'arguments':args})
                self.assertEqual(answer['isError'], error, answer)
                return json.loads(answer['content'][0]['text'])
            p = start()
            init(p)
            reset_cmd = [sys.executable, str(ROOT / 'scripts/codex_memory_reset.py'), '--root', str(root)]
            busy = subprocess.run(reset_cmd, env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(busy.returncode, 2)
            self.assertEqual(json.loads(busy.stdout)['error'], 'StorageBusy')
            status = call(p, 'memory_status', {})
            base = {'record_id':'a-old','kind':'requirement','text':'Do not exceed 30 retries.',
                    'source_ref':'synthetic:requirement.txt','reviewed':True}
            call(p, 'memory_record', base)
            self.assertTrue(call(p, 'memory_record', base)['replayed'])
            call(p, 'memory_record', {**base, 'text':'conflicting'}, error=True)
            call(p, 'memory_supersede', {**base, 'record_id':'b-current',
                'text':'Do not exceed 20 retries.', 'supersedes':'a-old'})
            call(p, 'memory_record', {**base, 'record_id':'c-note', 'kind':'observation',
                'text':'Synthetic status observed.'})
            self.assertEqual(call(p, 'memory_inspect', {'record_id':'a-old'})['record']['state'], 'superseded')
            self.assertTrue(call(p, 'memory_search', {'query':'snapshots','miss_guidance':True})['miss_guidance'])
            self.assertEqual(call(p, 'memory_search', {'query':'retries'})['active_context']['records'][0]['record_id'], 'b-current')
            self.assertEqual(call(p, 'memory_inventory', {'limit':1})['records'][0]['record_id'], 'a-old')
            call(p, 'memory_checkpoint', {'action':'resume','task_id':'missing'}, error=True)
            save = {'action':'save','task_id':'coding','checkpoint_id':'cp1','expected_generation':0,
                    'record_ids':['b-current'],'pending_steps':['continue'], 'state':{'step':'reviewed'},'reviewed':True}
            call(p, 'memory_checkpoint', save)
            call(p, 'memory_checkpoint', {**save, 'checkpoint_id':'cp2'}, error=True)
            stop(p)
            p = start()
            init(p)
            self.assertEqual(call(p, 'memory_status', {})['project_id'], status['project_id'])
            self.assertEqual(call(p, 'memory_checkpoint', {'action':'resume','task_id':'coding'})['state'], {'step':'reviewed'})
            source.write_text('Changed tracked source.\n')
            self.assertEqual(call(p, 'memory_checkpoint', {'action':'resume','task_id':'coding'}, error=True)['error'], 'StaleCheckpoint')
            stop(p)
            preview = subprocess.run(reset_cmd, env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(preview.returncode, 0, preview.stderr)
            self.assertEqual(json.loads(preview.stdout)['status'], 'preview')
            refused = subprocess.run([*reset_cmd, '--confirm', '0' * 64, '--quiescent'],
                env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(refused.returncode, 2)
            self.assertEqual(json.loads(refused.stdout)['status'], 'refused')
            # Exact disposable fixture only; this is not a real-user token workflow.
            retired = subprocess.run([*reset_cmd, '--confirm', json.loads(preview.stdout)['confirmation'], '--quiescent'],
                env=env, capture_output=True, text=True, timeout=15)
            self.assertEqual(retired.returncode, 0, retired.stderr)
            self.assertEqual(json.loads(retired.stdout)['status'], 'completed')
            self.assertFalse((root / '.local/episodic-memory/memory.db').exists())
