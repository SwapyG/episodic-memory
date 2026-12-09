#!/opt/homebrew/opt/python@3.14/bin/python3.14
"""Check and reuse the existing Click pilot under the current macOS account."""
import getpass
import hashlib
import json
import os
import pathlib
import platform
import shutil
import sqlite3
import subprocess
import sys
import tomllib

SOURCE = pathlib.Path('/Users/swapy/Developer/episodic-memory')
CLICK = pathlib.Path('/Users/swapy/Developer/memory-pilot/click')
ORACLE_HASH = '513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883'
CLICK_HEAD = '08b803cf32ceb2ae6a772c62d5da42757a897d44'
RUNTIME_BASE = '7c8954e80753806c0f4f386e798ab5caa75b7fb7'
EXTENSIONS = pathlib.Path('/Users/swapy/.vscode/extensions')
RECORD_ID = 'click-3016-compatibility-v1'
RECORD_TEXT = ('A help paragraph preceded by a standalone \\b line must remain unwrapped, '
               'with its explicit line breaks and indentation retained and the marker removed. '
               'Under existing default formatting behavior, ordinary paragraphs continue to reflow single newlines.')
RECORD_SOURCE = ('pallets/click@08b803cf32ceb2ae6a772c62d5da42757a897d44 '
                 'docs/documentation.md:212-272; tests/test_formatting.py::test_basic_functionality')


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def find_codex(extensions=EXTENSIONS):
    """Use PATH if present; otherwise accept only one installed extension client."""
    found = shutil.which('codex')
    if found:
        return pathlib.Path(found)
    matches = [p for p in extensions.glob('openai.chatgpt-*/bin/macos-aarch64/codex')
               if p.is_file() and os.access(p, os.X_OK)]
    return matches[0] if len(matches) == 1 else None


def command(argv, cwd=None):
    result = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=15,
                            env={'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1',
                                 'GIT_CONFIG_GLOBAL': '/dev/null', 'GIT_TERMINAL_PROMPT': '0'})
    if result.returncode:
        raise RuntimeError('command failed: ' + pathlib.Path(argv[0]).name)
    return result.stdout.strip()


def safe_path(path):
    path = pathlib.Path(os.path.abspath(path))
    return not any(part.is_symlink() for part in (path, *path.parents))


def verify_runtime():
    try:
        names = command(['/usr/bin/git', 'ls-tree', '-r', '--name-only', RUNTIME_BASE, '--',
                         'src/episodic_memory', 'src/episodic_memory_codex',
                         'scripts/codex_memory.py'], cwd=SOURCE).splitlines()
        if not names or 'scripts/codex_memory.py' not in names:
            return False
        for name in names:
            path = SOURCE / name
            if not safe_path(path) or not path.is_file():
                return False
            result = subprocess.run(['/usr/bin/git', 'show', RUNTIME_BASE + ':' + name],
                                    cwd=SOURCE, capture_output=True, timeout=15,
                                    env={'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1',
                                         'GIT_CONFIG_GLOBAL': '/dev/null'})
            if result.returncode or hashlib.sha256(result.stdout).hexdigest() != digest(path):
                return False
        return True
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        return False


def verify_config(root=CLICK, source=SOURCE):
    path = root / '.codex/config.toml'
    try:
        if not safe_path(path) or not path.is_file():
            return False
        server = tomllib.loads(path.read_text())['mcp_servers']['episodic_memory']
        return (server['command'] == str(root / '.venv/bin/python')
                and server['args'] == [str(source / 'scripts/codex_memory.py'), 'serve', '--root', str(root)]
                and server['cwd'] == str(root) and server['required'] is True)
    except (OSError, KeyError, TypeError, ValueError):
        return False


def verify_store(root=CLICK):
    path = root / '.local/episodic-memory/memory.db'
    try:
        if not safe_path(path) or not path.is_file():
            return False
        expected_project = 'codex:' + hashlib.sha256(str(root).encode()).hexdigest()
        conn = sqlite3.connect(path.as_uri() + '?mode=ro', uri=True, timeout=3)
        try:
            if conn.execute('PRAGMA integrity_check').fetchall() != [('ok',)]:
                return False
            if conn.execute('PRAGMA foreign_key_check').fetchall():
                return False
            if conn.execute('PRAGMA user_version').fetchone()[0] != 3:
                return False
            row = conn.execute('SELECT kind, text, state FROM records WHERE project_id=? AND record_id=?',
                               (expected_project, RECORD_ID)).fetchone()
            labels = conn.execute('SELECT e.source_ref FROM record_sources s JOIN events e '
                                  'ON e.project_id=s.project_id AND e.event_id=s.event_id '
                                  'WHERE s.project_id=? AND s.record_id=?',
                                  (expected_project, RECORD_ID)).fetchall()
            return row == ('requirement', RECORD_TEXT, 'active') and (RECORD_SOURCE,) in labels
        finally:
            conn.close()
    except (OSError, sqlite3.Error, ValueError):
        return False


def preflight():
    report = {'platform': platform.platform(), 'architecture': platform.machine(),
              'python': platform.python_version(), 'current_user': getpass.getuser(),
              'target': str(CLICK), 'checks': {}, 'launch_ready': False,
              'privacy': 'NOT VERIFIED: authenticated client tool confinement'}
    checks = report['checks']
    checks['macos'] = platform.system() == 'Darwin'
    checks['python_3_12'] = sys.version_info >= (3, 12)
    checks['source_paths_safe'] = all(safe_path(p) for p in (SOURCE, CLICK))
    checks['disk_free_bytes'] = shutil.disk_usage(pathlib.Path.home()).free
    codex = find_codex()
    checks['codex_present'] = codex is not None
    if checks['codex_present']:
        try:
            report['codex_version'] = command([str(codex), '--version'])
            report['codex_path'] = str(codex)
        except (OSError, RuntimeError, subprocess.TimeoutExpired):
            report['codex_version'] = 'UNAVAILABLE'
    try:
        checks['click_revision'] = command(['/usr/bin/git', 'rev-parse', 'HEAD'], cwd=CLICK) == CLICK_HEAD
        checks['click_clean'] = not command(['/usr/bin/git', 'status', '--porcelain', '--untracked-files=all'], cwd=CLICK)
    except (OSError, RuntimeError, subprocess.TimeoutExpired):
        checks['click_revision'] = checks['click_clean'] = False
    try:
        oracle = SOURCE / '.local/p5b-20261205/test_acceptance_v1.py'
        checks['oracle_hash'] = safe_path(oracle) and digest(oracle) == ORACLE_HASH
    except OSError:
        checks['oracle_hash'] = False
    checks['runtime_hashes'] = verify_runtime()
    checks['venv_python'] = (CLICK / '.venv/bin/python').is_file()
    checks['project_config'] = verify_config()
    checks['approved_memory_record'] = verify_store()
    return report


def setup_ok(report):
    required = ('macos', 'python_3_12', 'source_paths_safe', 'codex_present',
                'click_revision', 'click_clean', 'oracle_hash', 'runtime_hashes',
                'venv_python', 'project_config', 'approved_memory_record')
    return all(report['checks'].get(key) is True for key in required)


def show(report):
    print('\n[1/3] Environment')
    print('OS:', report['platform'], '| CPU:', report['architecture'], '| Python:', report['python'])
    print('Current account:', report['current_user'], '| Codex:', report.get('codex_version', 'NOT FOUND'))
    print('\n[2/3] Existing Click setup:', report['target'])
    for name, value in report['checks'].items():
        print(' ', name + ':', value)
    print('\n[3/3] Existing setup:', 'VERIFIED' if setup_ok(report) else 'NEEDS ATTENTION')
    print('Development launch:', 'BLOCKED — ' + report['privacy'])
    print('No account was created; the existing Click store was checked read-only.')


def main():
    if sys.argv[1:] == ['--preview']:
        show(preflight())
        return 0
    if len(sys.argv) > 1:
        print('Usage: MemoryPilotSetup.command [--preview]')
        return 2
    while True:
        print('\nMemory Pilot Setup — current macOS account')
        print('1. Preview setup\n2. Use existing Click setup\n3. Verify setup\n'
              '4. Launch development session\n5. View setup report\n6. Exit')
        try:
            choice = input('Choose 1–6: ').strip()
        except (EOFError, KeyboardInterrupt):
            print('\nClosed without making changes.')
            return 0
        if choice == '6':
            return 0
        if choice in ('1', '2', '3', '5'):
            report = preflight()
            show(report)
            if choice == '2' and setup_ok(report):
                print('Existing Click checkout, configuration and approved memory are ready to reuse.')
                print('No record was rewritten and no duplicate onboarding calls were made.')
        elif choice == '4':
            print('\nBLOCKED: The authenticated client’s shell, file, patch, MCP and connector '
                  'privacy controls have not all been verified. No model session was launched.')
        else:
            print('Enter a number from 1 to 6.')


if __name__ == '__main__':
    sys.exit(main())
