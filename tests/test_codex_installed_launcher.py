"""Configuration of the installed-module launcher using a disposable project."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import tomllib
import unittest

from episodic_memory_codex import Adapter, configure

ROOT = Path(__file__).resolve().parents[1]


class InstalledLauncherTests(unittest.TestCase):
    def test_module_configuration_runs_seven_tool_server(self):
        with tempfile.TemporaryDirectory(prefix='.installed-launch-', dir=ROOT) as temp:
            project = Path(temp)
            Adapter(project).setup()
            configure(project, None)
            config = tomllib.loads((project / '.codex/config.toml').read_text())
            server = config['mcp_servers']['episodic_memory']
            self.assertEqual(server['args'][:2], ['-m', 'episodic_memory_codex.launcher'])
            self.assertEqual(server['command'], sys.executable)
            init = {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize',
                    'params': {'protocolVersion': '2025-06-18', 'capabilities': {},
                               'clientInfo': {'name': 'test', 'version': '1'}}}
            listing = {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list', 'params': {}}
            data = ''.join(json.dumps(item) + '\n' for item in (init, listing))
            env = os.environ.copy()
            env['PYTHONPATH'] = str(ROOT / 'src')
            result = subprocess.run([server['command'], *server['args']], input=data,
                                    text=True, capture_output=True, cwd=server['cwd'],
                                    env=env, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            responses = [json.loads(line) for line in result.stdout.splitlines()]
            self.assertEqual(len(responses[1]['result']['tools']), 7)

    def test_source_configuration_keeps_launcher(self):
        with tempfile.TemporaryDirectory(prefix='.source-launch-', dir=ROOT) as temp:
            project = Path(temp)
            launcher = ROOT / 'scripts/codex_memory.py'
            configure(project, launcher)
            config = tomllib.loads((project / '.codex/config.toml').read_text())
            self.assertEqual(config['mcp_servers']['episodic_memory']['args'][0],
                             str(launcher))
