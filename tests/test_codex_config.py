from pathlib import Path
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

from episodic_memory import InvalidInput
from episodic_memory_codex import configure


ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'scripts/codex_memory.py'


class ConfigureTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='.config-test-', dir=ROOT)
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.directory = self.root / '.codex'
        self.config = self.directory / 'config.toml'

    def write_config(self, content):
        self.directory.mkdir(exist_ok=True)
        self.config.write_bytes(content)

    def configure_and_read(self):
        self.assertEqual(configure(self.root, LAUNCHER), str(self.config))
        parsed = tomllib.loads(self.config.read_text(encoding='utf-8'))
        self.assertEqual(parsed['mcp_servers']['episodic_memory'], {
            'command': sys.executable,
            'args': [str(LAUNCHER), 'serve', '--root', str(self.root)],
            'cwd': str(self.root),
            'required': True,
            'tool_timeout_sec': 15,
        })
        return parsed

    def test_configures_existing_empty_file(self):
        self.write_config(b'')
        self.configure_and_read()

    def test_creates_missing_config(self):
        self.configure_and_read()

    def test_preserves_original_byte_prefix_and_unrelated_settings(self):
        original = '# café\r\nmodel = "example"\r\n[mcp_servers.other]\r\ncommand = "other"'.encode('utf-8')
        self.write_config(original)
        parsed = self.configure_and_read()
        self.assertTrue(self.config.read_bytes().startswith(original))
        self.assertEqual(parsed['model'], 'example')
        self.assertEqual(parsed['mcp_servers']['other'], {'command': 'other'})

    def test_rejects_preexisting_entry(self):
        original = b'[mcp_servers.episodic_memory]\ncommand = "example"\n'
        self.write_config(original)
        with self.assertRaisesRegex(InvalidInput, 'MCP entry exists'):
            configure(self.root, LAUNCHER)
        self.assertEqual(self.config.read_bytes(), original)

    def test_rejects_repeat_configuration(self):
        self.configure_and_read()
        original = self.config.read_bytes()
        with self.assertRaisesRegex(InvalidInput, 'MCP entry exists'):
            configure(self.root, LAUNCHER)
        self.assertEqual(self.config.read_bytes(), original)

    def test_rejects_invalid_toml(self):
        for original in (b'model = [\n', b'[mcp_servers.other]\n[mcp_servers.other]\n'):
            with self.subTest(original=original):
                self.write_config(original)
                with self.assertRaises(tomllib.TOMLDecodeError):
                    configure(self.root, LAUNCHER)
                self.assertEqual(self.config.read_bytes(), original)

    def test_rejects_valid_toml_that_cannot_accept_server_table(self):
        original = b'mcp_servers = { other = { command = "example" } }\n'
        self.write_config(original)
        with self.assertRaises(tomllib.TOMLDecodeError):
            configure(self.root, LAUNCHER)
        self.assertEqual(self.config.read_bytes(), original)

    def test_rejects_symlink_config_directory(self):
        target = self.root / 'target'
        target.mkdir()
        target_config = target / 'config.toml'
        target_config.write_bytes(b'model = "example"\n')
        self.directory.symlink_to(target, target_is_directory=True)

        with self.assertRaises(InvalidInput):
            configure(self.root, LAUNCHER)
        self.assertEqual(self.directory.readlink(), target)
        self.assertEqual(target_config.read_bytes(), b'model = "example"\n')

    def test_rejects_symlink_config_file(self):
        target = self.root / 'target.toml'
        target.write_bytes(b'model = "example"\n')
        self.directory.mkdir()
        self.config.symlink_to(target)

        with self.assertRaises(InvalidInput):
            configure(self.root, LAUNCHER)
        self.assertEqual(self.config.readlink(), target)
        self.assertEqual(target.read_bytes(), b'model = "example"\n')

    def test_write_open_denial_preserves_config(self):
        original = b'model = "example"\n'
        self.write_config(original)
        original_open = Path.open

        def deny_write_open(path, mode='r', *args, **kwargs):
            if path == self.config and any(flag in mode for flag in 'wax+'):
                raise PermissionError('config write denied')
            return original_open(path, mode, *args, **kwargs)

        with patch.object(Path, 'open', deny_write_open):
            with self.assertRaisesRegex(PermissionError, 'config write denied'):
                configure(self.root, LAUNCHER)
        self.assertEqual(self.config.read_bytes(), original)
