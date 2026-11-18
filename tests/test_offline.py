import ast
from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import subprocess
import sys
import tomllib
import traceback

from episodic_memory import EventInput, IdempotencyConflict, Store, __version__
from support import StoreTest


class A08Offline(StoreTest):
    def test_no_payload_in_output_or_error_trace(self):
        canary = 'SYNTHETIC_CANARY_DO_NOT_LOG_250'
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            self.store.append_events('alpha', 'early', [EventInput('same', 'note', canary)])
            try:
                self.store.append_events('alpha', 'early', [EventInput('same', 'note', 'other')])
            except IdempotencyConflict:
                trace = traceback.format_exc()
            else:
                self.fail('expected conflict')
        self.assertEqual(output.getvalue(), '')
        self.assertEqual(errors.getvalue(), '')
        self.assertNotIn(canary, trace)

    def test_offline_fresh_import_and_roundtrip(self):
        script = '''
import sys
attempts=[]
def deny(event, args):
    if event.startswith('socket.'):
        attempts.append(event)
        raise RuntimeError('network denied')
sys.addaudithook(deny)
from episodic_memory import Store, EventInput
with Store(sys.argv[1]) as store:
    store.create_project('offline', 'synthetic')
    store.create_episode('offline', 'one')
    result=store.append_events('offline', 'one', [EventInput('key','note','Do not call network.')])
    assert store.read_events('offline','one') == result.events
assert attempts == [], attempts
print('offline import/write/read passed; network attempts=0')
'''
        result = subprocess.run([sys.executable, '-c', script, str(self.path.parent / 'offline.db')],
                                capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), 'offline import/write/read passed; network attempts=0')

    def test_runtime_dependencies_and_metadata(self):
        data = tomllib.loads(Path('pyproject.toml').read_text())
        self.assertEqual(data['project']['version'], __version__)
        self.assertEqual(data['project']['requires-python'], '>=3.12')
        self.assertEqual(data['project']['dependencies'], [])
        for path in Path('src/episodic_memory').glob('*.py'):
            tree = ast.parse(path.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    roots = [alias.name.split('.')[0] for alias in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    roots = [node.module.split('.')[0]]
                else:
                    continue
                self.assertTrue(set(roots) <= sys.stdlib_module_names, (path, roots))
                self.assertTrue(set(roots).isdisjoint({'socket', 'urllib', 'http', 'subprocess'}), (path, roots))

    def test_git_ignores_and_no_later_phase_api(self):
        names = ['sample.db', 'sample.db-wal', 'sample.db-shm', 'sample.sqlite3',
                 '.venv/test', '__pycache__/a.pyc', '.env', '.aws/credentials',
                 'private.key', 'dist/a.whl', 'src/example.egg-info/PKG-INFO']
        result = subprocess.run(['git', 'check-ignore', '--stdin'], input='\n'.join(names)+'\n',
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(set(result.stdout.splitlines()), set(names))
        for name in ('retrieve', 'put_records', 'assemble_context', 'checkpoint', 'resume'):
            self.assertFalse(hasattr(Store, name))
