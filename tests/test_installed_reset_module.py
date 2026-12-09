"""Guarded reset module; destructive actions only in newly owned fixtures."""
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ResetModuleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='.reset-module-fixture-', dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.python = os.environ.get('P6EA_INSTALLED_PY', sys.executable)
        self.env = os.environ.copy()
        self.env.pop('P6EA_INSTALLED_PY', None)
        if self.python == sys.executable:
            self.env['PYTHONPATH'] = str(ROOT / 'src')
        else:
            self.env.pop('PYTHONPATH', None)
            self.env['PYTHONNOUSERSITE'] = '1'
        setup = subprocess.run([self.python, '-m', 'episodic_memory_codex', 'setup',
                                '--root', str(self.root)], cwd='/private/tmp',
                               env=self.env, text=True, capture_output=True, timeout=15)
        self.assertEqual(setup.returncode, 0, setup.stderr)
        self.db = self.root / '.local/episodic-memory/memory.db'
        self.assertTrue(self.db.is_file())
        self.assertEqual(self.db.parent.parent.parent, self.root)

    def command(self, *args):
        return subprocess.run([self.python, '-m', 'episodic_memory_codex.reset',
                               '--root', str(self.root), *args], cwd='/private/tmp',
                              env=self.env, text=True, capture_output=True, timeout=15)

    def test_preview_and_explicit_fixture_reset(self):
        before = self.db.read_bytes()
        preview = self.command()
        self.assertEqual(preview.returncode, 0, preview.stderr)
        data = json.loads(preview.stdout)
        self.assertEqual(data['status'], 'preview')
        self.assertEqual(self.db.read_bytes(), before)
        refused = self.command('--confirm', data['confirmation'])
        self.assertEqual(refused.returncode, 2)
        self.assertEqual(json.loads(refused.stdout)['status'], 'refused')
        self.assertEqual(self.db.read_bytes(), before)
        wrong = self.command('--confirm', '0' * 64, '--quiescent')
        self.assertEqual(wrong.returncode, 2)
        self.assertTrue(self.db.is_file())
        # The exact target is the freshly-created fixture above, never task memory.
        done = self.command('--confirm', data['confirmation'], '--quiescent')
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(done.stdout)['status'], 'completed')
        self.assertFalse(self.db.exists())

    def test_invalid_option_never_deletes(self):
        result = self.command('--not-a-real-option')
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(self.db.is_file())

    def test_live_cooperative_server_refuses_reset(self):
        server = subprocess.Popen([self.python, '-m', 'episodic_memory_codex.launcher',
                                   'serve', '--root', str(self.root)], cwd='/private/tmp',
                                  env=self.env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                  stderr=subprocess.PIPE)
        try:
            init = {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                    'params': {'protocolVersion': '2025-06-18', 'capabilities': {},
                               'clientInfo': {'name': 'fixture', 'version': '1'}}}
            server.stdin.write((json.dumps(init) + '\n').encode())
            server.stdin.flush()
            self.assertTrue(select.select([server.stdout], [], [], 10)[0])
            self.assertEqual(json.loads(server.stdout.readline())['id'], 1)
            result = self.command()
            self.assertEqual(result.returncode, 2)
            self.assertEqual(json.loads(result.stdout)['error'], 'StorageBusy')
            self.assertTrue(self.db.is_file())
        finally:
            if server.poll() is None:
                server.stdin.close()
                server.stdin = None
            server.communicate(timeout=10)

    def test_shared_foreign_project_store_is_refused(self):
        code = ("from episodic_memory import CheckpointStore;import sys;"
                "s=CheckpointStore(sys.argv[1]);"
                "s.create_project('foreign','synthetic:foreign');s.close()")
        subprocess.run([self.python, '-c', code, str(self.db)], cwd='/private/tmp',
                       env=self.env, capture_output=True, timeout=15, check=True)
        result = self.command()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)['status'], 'refused')
        self.assertTrue(self.db.is_file())

    def test_stale_confirmation_and_unrelated_file(self):
        protected = self.root / 'backup.txt'
        protected.write_text('synthetic backup')
        preview = json.loads(self.command().stdout)
        args = {'record_id': 'new', 'kind': 'requirement', 'text': 'Synthetic rule.',
                'source_ref': 'synthetic:source', 'reviewed': True}
        subprocess.run([self.python, '-m', 'episodic_memory_codex', 'call',
                        '--root', str(self.root), '--tool', 'memory_record',
                        '--arguments', json.dumps(args)], cwd='/private/tmp',
                       env=self.env, capture_output=True, timeout=15, check=True)
        result = self.command('--confirm', preview['confirmation'], '--quiescent')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)['status'], 'refused')
        self.assertEqual(protected.read_text(), 'synthetic backup')
        self.assertTrue(self.db.is_file())

    def test_unsafe_path_and_unexpected_sidecar_refused(self):
        alias = self.root / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        result = subprocess.run([self.python, '-m', 'episodic_memory_codex.reset',
                                 '--root', str(alias)], cwd='/private/tmp', env=self.env,
                                text=True, capture_output=True, timeout=15)
        self.assertEqual(result.returncode, 2)
        self.assertTrue(self.db.is_file())
        sidecar = self.db.with_name('memory.db-wal')
        sidecar.write_bytes(b'synthetic-nonempty-wal')
        result = self.command()
        self.assertEqual(result.returncode, 2)
        self.assertEqual(json.loads(result.stdout)['status'], 'refused')
        self.assertEqual(sidecar.read_bytes(), b'synthetic-nonempty-wal')
        self.assertTrue(self.db.is_file())
