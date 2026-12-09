import hashlib
import importlib.util
import pathlib
import sqlite3
import tempfile
import unittest
from unittest import mock

PATH = pathlib.Path(__file__).resolve().parents[1] / 'tools/memory_pilot_setup.py'
spec = importlib.util.spec_from_file_location('memory_pilot_setup', PATH)
setup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(setup)


class SetupSafetyTests(unittest.TestCase):
    def test_codex_discovery_fails_closed_on_ambiguity(self):
        with tempfile.TemporaryDirectory() as temp, mock.patch.object(setup.shutil, 'which', return_value=None):
            root = pathlib.Path(temp).resolve()
            self.assertIsNone(setup.find_codex(root))
            for name in ('openai.chatgpt-one', 'openai.chatgpt-two'):
                file = root / name / 'bin/macos-aarch64/codex'
                file.parent.mkdir(parents=True)
                file.write_text('fixture')
                file.chmod(0o700)
                if name.endswith('one'):
                    self.assertEqual(setup.find_codex(root), file)
            self.assertIsNone(setup.find_codex(root))

    def test_symlink_is_refused(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp).resolve()
            (root / 'real').mkdir()
            (root / 'link').symlink_to(root / 'real')
            self.assertFalse(setup.safe_path(root / 'link' / 'child'))

    def test_config_must_point_to_exact_project_and_launcher(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp).resolve()
            (root / '.codex').mkdir()
            f = root / '.codex/config.toml'
            f.write_text('[mcp_servers.episodic_memory]\ncommand = "' + str(root) +
                         '/.venv/bin/python"\nargs = ["/source/scripts/codex_memory.py", '
                         '"serve", "--root", "' + str(root) + '"]\ncwd = "' +
                         str(root) + '"\nrequired = true\n')
            self.assertTrue(setup.verify_config(root, pathlib.Path('/source')))
            f.write_text(f.read_text().replace('required = true', 'required = false'))
            self.assertFalse(setup.verify_config(root, pathlib.Path('/source')))

    def test_store_checks_exact_active_text_source_and_project(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp).resolve()
            db = root / '.local/episodic-memory/memory.db'
            db.parent.mkdir(parents=True)
            project = 'codex:' + hashlib.sha256(str(root).encode()).hexdigest()
            c = sqlite3.connect(db)
            c.executescript("""PRAGMA user_version=3;
                CREATE TABLE records(project_id,record_id,kind,text,state);
                CREATE TABLE events(project_id,event_id,source_ref);
                CREATE TABLE record_sources(project_id,record_id,event_id);""")
            c.execute('INSERT INTO records VALUES(?,?,?,?,?)',
                      (project, setup.RECORD_ID, 'requirement', setup.RECORD_TEXT, 'active'))
            c.execute('INSERT INTO events VALUES(?,?,?)', (project, 'event', setup.RECORD_SOURCE))
            c.execute('INSERT INTO record_sources VALUES(?,?,?)', (project, setup.RECORD_ID, 'event'))
            c.commit()
            self.assertTrue(setup.verify_store(root))
            c.execute("UPDATE records SET state='superseded'")
            c.commit()
            self.assertFalse(setup.verify_store(root))
            c.close()

    def test_missing_store_and_config_fail_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = pathlib.Path(temp).resolve()
            self.assertFalse(setup.verify_store(root))
            self.assertFalse(setup.verify_config(root, root))

    def test_launch_remains_blocked(self):
        with mock.patch.object(setup.sys, 'argv', ['MemoryPilotSetup.command']), \
             mock.patch('builtins.input', side_effect=['4', '6']), \
             mock.patch('builtins.print') as output, \
             mock.patch.object(setup.subprocess, 'run', side_effect=AssertionError('unexpected process')):
            self.assertEqual(setup.main(), 0)
        self.assertIn('No model session was launched', ' '.join(map(str, output.call_args_list)))

    def test_missing_required_check_blocks_setup(self):
        self.assertFalse(setup.setup_ok({'checks': {'macos': True}}))


if __name__ == '__main__':
    unittest.main()
