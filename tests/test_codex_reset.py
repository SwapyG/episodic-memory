"""Owner reset acceptance: destructive actions are confined to disposable stores."""
import json
from contextlib import closing
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import unittest
from unittest.mock import patch

from episodic_memory import CheckpointStore, StorageBusy, StorageFailure
from episodic_memory_codex import Adapter, TOOLS
from test_codex_adapter import Client, ROOT, record
import test_codex_freshness as freshness

RESET = ROOT / 'scripts/codex_memory_reset.py'
ARTIFACTS = ('memory.db-wal', 'memory.db-shm', 'memory.db-journal', 'memory.db')


class OwnerResetTests(unittest.TestCase):
    setUp = freshness.FreshnessScope.setUp
    git = freshness.FreshnessScope.git
    write = freshness.FreshnessScope.write
    save = freshness.FreshnessScope.save

    def maintain(self, root=None, **args):
        from episodic_memory_codex.reset import maintain
        return maintain(root or self.root, **args)

    def populate(self):
        self.write(); self.save()
        folder = self.root / '.codex'; folder.mkdir()
        (folder / 'config.toml').write_bytes(b'# retained fixture configuration\n')

    def snapshot(self):
        return {p.name: p.read_bytes() for p in self.adapter.path.parent.iterdir() if p.is_file()}

    def execute(self, preview=None):
        preview = preview or self.maintain()
        self.assertEqual(preview['status'], 'preview', preview)
        return self.maintain(confirm=preview['confirmation'], quiescent=True)

    def child(self, code, *args):
        env = {**os.environ, 'PYTHONPATH': str(ROOT / 'src')}
        return subprocess.run([sys.executable, '-c', code, *map(str, args)],
                              capture_output=True, timeout=10, env=env)

    def hold(self, code):
        env = {**os.environ, 'PYTHONPATH': str(ROOT / 'src')}
        process = subprocess.Popen([sys.executable, '-c', code, str(self.root)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
        self.addCleanup(lambda: self.stop(process))
        import select
        self.assertTrue(select.select([process.stdout], [], [], 10)[0])
        self.assertEqual(process.stdout.readline(), b'READY\n')
        return process

    @staticmethod
    def stop(process):
        if process.poll() is None: process.terminate()
        process.communicate(timeout=5)

    def test_preview_is_non_destructive_and_bound_to_project_and_store(self):
        self.populate(); before = self.snapshot()
        result = self.maintain()
        self.assertEqual(result['status'], 'preview')
        self.assertEqual(result['project_id'], self.adapter.project)
        self.assertEqual([a['name'] for a in result['artifacts']], ['memory.db'])
        self.assertEqual(len(result['confirmation']), 64)
        self.assertEqual(before, self.snapshot())
        self.assertNotIn('Maintenance is pending', json.dumps(result))
        self.assertEqual(result, self.maintain())

    def test_confirmation_wrong_missing_quiescence_and_wrong_project(self):
        self.populate(); before = self.snapshot(); preview = self.maintain()
        self.assertEqual(self.maintain()['status'], 'preview')
        self.assertEqual(self.maintain(confirm=preview['confirmation'])['status'], 'refused')
        self.assertEqual(self.maintain(confirm='0' * 64, quiescent=True)['status'], 'refused')
        other = self.root / 'other'; other.mkdir(); Adapter(other).setup()
        self.assertEqual(self.maintain(other, confirm=preview['confirmation'], quiescent=True)['status'], 'refused')
        self.assertEqual(before, self.snapshot())

    def test_populated_reset_preserves_other_project_config_sources_and_backup(self):
        self.populate()
        backup = self.root / 'retained-backup.db'
        source = sqlite3.connect(self.adapter.path); target = sqlite3.connect(backup)
        try: source.backup(target)
        finally: source.close(); target.close()
        other = self.root / 'other'; other.mkdir(); b = Adapter(other); b.setup()
        b.call('memory_record', record('other', 'Separate project.'))
        protected = [backup, b.path, self.source, self.root / '.codex/config.toml']
        original = {p: p.read_bytes() for p in protected}
        result = self.execute()
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(result['removed'], ['memory.db'])
        self.assertEqual(result['remaining'], [])
        self.assertTrue(self.adapter.path.parent.is_dir())
        for p, content in original.items(): self.assertEqual(p.read_bytes(), content)
        with closing(sqlite3.connect(backup)) as db:
            self.assertEqual(db.execute('SELECT count(*) FROM records').fetchone(), (1,))
            self.assertEqual(db.execute('SELECT count(*) FROM checkpoints').fetchone(), (1,))

    def test_valid_empty_wal_and_shm_are_removed_after_actual_process_exit(self):
        self.populate()
        code = "import sqlite3,sys,os; c=sqlite3.connect(sys.argv[1]); c.execute('SELECT * FROM projects').fetchall(); c.execute('PRAGMA wal_checkpoint(TRUNCATE)'); os._exit(0)"
        self.assertEqual(self.child(code, self.adapter.path).returncode, 0)
        self.assertEqual(Path(str(self.adapter.path) + '-wal').stat().st_size, 0)
        self.assertTrue(Path(str(self.adapter.path) + '-shm').is_file())
        original = self.snapshot(); preview = self.maintain()
        self.assertEqual(original, self.snapshot())
        result = self.execute(preview)
        self.assertEqual(result['status'], 'completed', result)
        self.assertEqual(set(result['removed']), {'memory.db', 'memory.db-wal', 'memory.db-shm'})

    def test_cold_persistent_journal_is_removed(self):
        self.populate()
        code = "import sqlite3,sys; c=sqlite3.connect(sys.argv[1]); c.execute('PRAGMA journal_mode=PERSIST'); c.execute('PRAGMA user_version=3'); c.close()"
        self.assertEqual(self.child(code, self.adapter.path).returncode, 0)
        journal = Path(str(self.adapter.path) + '-journal')
        self.assertTrue(journal.is_file())
        self.assertEqual(journal.read_bytes()[:28], b'\0' * 28)
        result = self.execute()
        self.assertEqual(result['status'], 'completed', result)
        self.assertIn('memory.db-journal', result['removed'])

    def test_nonempty_wal_hot_journal_and_orphan_sidecars_refused(self):
        for suffix, data in [('-wal', b'not-checkpointed'), ('-journal', b'hot-journal'), ('-shm', b'orphan')]:
            path = Path(str(self.adapter.path) + suffix); path.write_bytes(data)
            try:
                before = self.snapshot()
                self.assertEqual(self.maintain()['status'], 'refused')
                self.assertEqual(before, self.snapshot())
            finally: path.unlink()

    def test_symlinks_hardlinks_directories_and_fifo_refused(self):
        target = self.adapter.path; retained = target.with_name('retained.db'); target.rename(retained)
        for kind in ('symlink', 'hardlink', 'directory', 'fifo'):
            if kind == 'symlink': target.symlink_to(retained)
            elif kind == 'hardlink': os.link(retained, target)
            elif kind == 'directory': target.mkdir()
            else: os.mkfifo(target)
            try: self.assertEqual(self.maintain()['status'], 'refused', kind)
            finally:
                if kind == 'directory': target.rmdir()
                else: target.unlink()
        retained.rename(target)

    def test_symlinked_parent_unsafe_directory_and_traversal_refused(self):
        directory = self.adapter.path.parent; saved = directory.with_name('retained'); directory.rename(saved)
        directory.symlink_to(saved, target_is_directory=True)
        try: self.assertEqual(self.maintain()['status'], 'refused')
        finally: directory.unlink(); saved.rename(directory)
        directory.chmod(0o777)
        try: self.assertEqual(self.maintain()['status'], 'refused')
        finally: directory.chmod(0o700)
        self.assertEqual(self.maintain(self.root / 'child/..')['status'], 'refused')

    def test_sidecar_symlink_and_hardlink_refused(self):
        path = Path(str(self.adapter.path) + '-wal')
        path.symlink_to(self.source)
        try: self.assertEqual(self.maintain()['status'], 'refused')
        finally: path.unlink()
        os.link(self.source, path)
        try: self.assertEqual(self.maintain()['status'], 'refused')
        finally: path.unlink()

    def test_changed_store_and_parent_identity_reject_old_confirmation(self):
        preview = self.maintain(); self.write()
        self.assertEqual(self.maintain(confirm=preview['confirmation'], quiescent=True)['status'], 'refused')
        preview = self.maintain(); parent = self.adapter.path.parent; saved = parent.with_name('old-parent')
        parent.rename(saved); parent.mkdir(mode=0o700)
        (saved / 'memory.db').rename(parent / 'memory.db')
        try: self.assertEqual(self.maintain(confirm=preview['confirmation'], quiescent=True)['status'], 'refused')
        finally: (parent / 'memory.db').rename(saved / 'memory.db'); parent.rmdir(); saved.rename(parent)

    def test_substitution_before_unlink_preserves_substituted_file(self):
        from episodic_memory_codex import reset
        self.populate(); preview = self.maintain(); saved = self.adapter.path.with_name('retained.db')
        original = reset.validate_targets
        calls = 0
        def substitute(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2:
                self.adapter.path.rename(saved); self.adapter.path.write_bytes(b'unrelated replacement')
            return original(*args, **kwargs)
        with patch.object(reset, 'validate_targets', side_effect=substitute):
            result = self.execute(preview)
        self.assertEqual(result['status'], 'refused', result)
        self.assertEqual(result['removed'], [])
        self.assertEqual(self.adapter.path.read_bytes(), b'unrelated replacement')
        self.assertTrue(saved.is_file())

    def test_failure_before_first_and_after_one_removal_are_accurate(self):
        from episodic_memory_codex import reset
        Path(str(self.adapter.path) + '-wal').write_bytes(b'')
        preview = self.maintain(); original = reset.unlink_artifact
        with patch.object(reset, 'unlink_artifact', side_effect=PermissionError('sensitive path')):
            first = self.execute(preview)
        self.assertEqual(first['status'], 'refused')
        self.assertEqual(first['removed'], [])
        self.assertEqual(set(first['remaining']), {'memory.db-wal', 'memory.db'})
        def fail_main(name, directory_fd):
            if name == 'memory.db': raise OSError('sensitive path')
            return original(name, directory_fd)
        with patch.object(reset, 'unlink_artifact', side_effect=fail_main): result = self.execute(preview)
        self.assertEqual(result['status'], 'partial_failure', result)
        self.assertEqual(result['removed'], ['memory.db-wal'])
        self.assertEqual(result['remaining'], ['memory.db'])
        self.assertTrue(result['may_be_incomplete'])
        self.assertNotIn('sensitive path', json.dumps(result))

    def test_directory_permissions_changed_before_unlink_are_rejected(self):
        from episodic_memory_codex import reset
        preview = self.maintain(); original = reset.validate_targets; calls = 0
        def change(*args, **kwargs):
            nonlocal calls
            calls += 1
            if calls == 2: self.adapter.path.parent.chmod(0o777)
            return original(*args, **kwargs)
        try:
            with patch.object(reset, 'validate_targets', side_effect=change): result = self.execute(preview)
            self.assertEqual(result['status'], 'refused')
            self.assertEqual(result['removed'], [])
            self.assertTrue(self.adapter.path.exists())
        finally: self.adapter.path.parent.chmod(0o700)

    def test_absent_repeated_reset_never_creates_database(self):
        preview = self.maintain(); self.execute(preview)
        self.assertEqual(self.maintain()['status'], 'already_absent')
        self.assertEqual(self.maintain(confirm=preview['confirmation'], quiescent=True)['status'], 'refused')
        self.assertFalse(self.adapter.path.exists())
        empty = self.root / 'empty'; empty.mkdir()
        self.assertEqual(self.maintain(empty)['status'], 'already_absent')
        self.assertEqual(list(empty.iterdir()), [])

    def test_multiple_projects_in_one_database_are_not_deleted(self):
        with self.adapter.open() as store: store.create_project('foreign', 'synthetic:other')
        before = self.snapshot()
        self.assertEqual(self.maintain()['status'], 'refused')
        self.assertEqual(before, self.snapshot())

    def test_corrupt_store_refuses_without_payload_or_deletion(self):
        self.adapter.path.write_bytes(b'synthetic private content, not a SQLite database')
        before = self.snapshot(); result = self.maintain()
        self.assertEqual(result['status'], 'refused')
        self.assertEqual(result['removed'], [])
        self.assertNotIn('synthetic private content', json.dumps(result))
        self.assertEqual(before, self.snapshot())

    def test_failed_connection_close_retains_lease_until_successful_close(self):
        store = self.adapter.open()
        try:
            with patch.object(CheckpointStore, 'close', side_effect=StorageFailure('close failed')):
                with self.assertRaises(StorageFailure): store.close()
            self.assertEqual(self.maintain()['status'], 'refused')
        finally: store.close()
        self.assertEqual(self.maintain()['status'], 'preview')

    def test_cooperative_connection_and_server_refuse_reset(self):
        with self.adapter.open(): self.assertEqual(self.maintain()['status'], 'refused')
        client = Client(self.root)
        try: self.assertEqual(self.maintain()['status'], 'refused')
        finally: client.close()
        self.assertEqual(self.maintain()['status'], 'preview')

    def test_separate_process_connection_and_sqlite_reader_conflicts(self):
        p = self.hold("from episodic_memory_codex import Adapter; import sys; s=Adapter(sys.argv[1]).open(); print('READY',flush=True); sys.stdin.read(1); s.close()")
        self.assertEqual(self.maintain()['status'], 'refused'); self.stop(p)
        p = self.hold("import sqlite3,sys; from pathlib import Path; c=sqlite3.connect(Path(sys.argv[1])/'.local/episodic-memory/memory.db'); c.execute('BEGIN'); c.execute('SELECT * FROM projects').fetchall(); print('READY',flush=True); sys.stdin.read(1)")
        self.assertEqual(self.maintain()['status'], 'refused'); self.stop(p)

    def test_maintenance_lease_excludes_reset_setup_and_readers_in_other_process(self):
        p = self.hold("from episodic_memory_codex.coordination import ProjectLease; import sys; lease=ProjectLease(sys.argv[1],exclusive=True); print('READY',flush=True); sys.stdin.read(1); lease.close()")
        self.assertEqual(self.maintain()['status'], 'refused')
        with self.assertRaises(StorageBusy): self.adapter.setup()
        with self.assertRaises(StorageBusy): self.adapter.call('memory_inventory', {})
        self.stop(p)
        self.assertEqual(self.maintain()['status'], 'preview')

    def test_two_actual_reset_attempts_are_excluded_until_first_completes(self):
        preview = self.maintain()
        code = '''
import sys,json
from episodic_memory_codex import reset
root=sys.argv[1]
preview=reset.maintain(root)
original=reset.validate_targets
paused=False
def pause(*args,**kwargs):
    global paused
    original(*args,**kwargs)
    if not paused:
        paused=True
        print('READY',flush=True)
        sys.stdin.read(1)
reset.validate_targets=pause
print(json.dumps(reset.maintain(root,confirm=preview['confirmation'],quiescent=True)),flush=True)
'''
        process = self.hold(code)
        self.assertEqual(self.execute(preview)['status'], 'refused')
        with self.assertRaises(StorageBusy): self.adapter.setup()
        process.stdin.write(b'x'); process.stdin.flush()
        output, error = process.communicate(timeout=10)
        self.assertEqual(process.returncode, 0, error)
        self.assertEqual(json.loads(output)['status'], 'completed')
        self.assertFalse(self.adapter.path.exists())

    def test_cli_default_preview_confirm_reset_explicit_setup_and_fresh_stdio(self):
        self.populate(); before = self.snapshot()
        preview = subprocess.run([sys.executable, str(RESET), '--root', str(self.root)], capture_output=True, timeout=10)
        self.assertEqual(preview.returncode, 0, preview.stderr)
        value = json.loads(preview.stdout); self.assertEqual(value['status'], 'preview')
        self.assertEqual(before, self.snapshot())
        done = subprocess.run([sys.executable, str(RESET), '--root', str(self.root), '--confirm', value['confirmation'], '--quiescent'], capture_output=True, timeout=10)
        self.assertEqual(done.returncode, 0, done.stdout)
        self.assertEqual(json.loads(done.stdout)['status'], 'completed')
        self.adapter.setup(); client = Client(self.root)
        try:
            self.assertEqual(client.call('memory_status', {})['health'], 'checked')
            inventory = client.call('memory_inventory', {})
            self.assertEqual(inventory['records'], []); self.assertTrue(inventory['exhausted'])
            for name,args in [('memory_inspect', {'record_id':'pending'}), ('memory_checkpoint', {'action':'resume','task_id':'maintenance'})]:
                self.assertTrue(client.rpc('tools/call', {'name':name,'arguments':args})['result']['isError'])
            client.call('memory_record', record('fresh', 'New formation.'))
            self.assertEqual(client.call('memory_inspect', {'record_id':'fresh'})['record']['text'], 'New formation.')
        finally: client.close()
        self.assertEqual(len(TOOLS), 7)
        self.assertNotIn('memory_reset', {t['name'] for t in TOOLS})
