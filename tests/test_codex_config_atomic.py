"""Configuration failure safety on disposable trusted local paths."""
from contextlib import contextmanager
import errno
import io
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

from episodic_memory import InvalidInput
from episodic_memory_codex import configure
from episodic_memory_codex.__main__ import main

ROOT = Path(__file__).resolve().parents[1]
LAUNCHER = ROOT / 'scripts/codex_memory.py'
try:
    import resource
except ImportError:
    resource = None


@contextmanager
def writing_fault(kind):
    """Exercise real partial writes, both on the old path and staging streams."""
    path_open, fdopen = Path.open, os.fdopen

    class Stream:
        def __init__(self, stream): self.stream = stream
        def __getattr__(self, name): return getattr(self.stream, name)
        def __enter__(self): return self
        def write(self, value):
            if kind == 'short':
                return self.stream.write(value[:10])
            if kind == 'partial':
                self.stream.write(value[:10]); self.stream.flush()
                raise OSError(errno.ENOSPC, 'controlled partial write')
            return self.stream.write(value)
        def flush(self):
            self.stream.flush()
            if kind == 'flush': raise OSError(errno.ENOSPC, 'controlled flush failure')
        def __exit__(self, typ, value, trace):
            try:
                if typ is None: self.flush()
            finally:
                self.stream.close()
            if typ is None and kind == 'close':
                raise OSError(errno.EIO, 'controlled close failure')
            return False

    def opened(path, mode='r', *args, **kwargs):
        stream = path_open(path, mode, *args, **kwargs)
        return Stream(stream) if mode == 'r+' or any(c in mode for c in 'wax') else stream

    with patch.object(Path, 'open', opened), patch.object(os, 'fdopen', lambda *a, **k: Stream(fdopen(*a, **k))):
        yield


class AtomicConfigureTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='.config-atomic-', dir=ROOT)
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.directory = self.root / '.codex'; self.directory.mkdir()
        self.config = self.directory / 'config.toml'

    def prepare(self, original):
        if self.config.exists() or self.config.is_symlink(): self.config.unlink()
        if original is not None: self.config.write_bytes(original)

    def assert_preserved(self, original):
        if original is None: self.assertFalse(self.config.exists())
        else: self.assertEqual(self.config.read_bytes(), original)
        self.assertEqual(sorted(p.name for p in self.directory.iterdir()), [] if original is None else ['config.toml'])

    def test_partial_write_failure_preserves_existing_empty_and_missing(self):
        for original in (b'model = "example"\n', b'', None):
            with self.subTest(original=original):
                self.prepare(original)
                with writing_fault('partial'), self.assertRaises(OSError) as caught:
                    configure(self.root, LAUNCHER)
                self.assertEqual(caught.exception.errno, errno.ENOSPC)
                self.assert_preserved(original)

    def test_flush_failure_preserves_existing_empty_and_missing(self):
        for original in (b'model = "example"\n', b'', None):
            with self.subTest(original=original):
                self.prepare(original)
                with writing_fault('flush'), self.assertRaises(OSError): configure(self.root, LAUNCHER)
                self.assert_preserved(original)

    def test_close_failure_preserves_existing_and_missing(self):
        for original in (b'model = "example"\n', None):
            with self.subTest(original=original):
                self.prepare(original)
                with writing_fault('close'), self.assertRaises(OSError): configure(self.root, LAUNCHER)
                self.assert_preserved(original)

    def test_short_write_is_rejected_without_publication(self):
        for original in (b'model = "example"\n', None):
            with self.subTest(original=original):
                self.prepare(original)
                with writing_fault('short'), self.assertRaises(OSError): configure(self.root, LAUNCHER)
                self.assert_preserved(original)

    def test_fsync_failure_preserves_existing_and_missing(self):
        for original in (b'model = "example"\n', None):
            with self.subTest(original=original):
                self.prepare(original)
                with patch('os.fsync', side_effect=OSError(errno.EIO, 'controlled sync failure')):
                    with self.assertRaises(OSError): configure(self.root, LAUNCHER)
                self.assert_preserved(original)

    def test_stage_mode_permission_failure_preserves_original(self):
        original = b'model = "example"\n'; self.prepare(original)
        with patch('os.fchmod', side_effect=PermissionError(errno.EPERM, 'controlled mode failure')):
            with self.assertRaises(PermissionError): configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_fdopen_failure_cleans_stage_and_closes_descriptor(self):
        original = b'model = "example"\n'; self.prepare(original)
        descriptors = []
        def fail(fd, *args, **kwargs):
            descriptors.append(fd)
            raise OSError(errno.EIO, 'controlled stream construction failure')
        with patch('os.fdopen', fail), self.assertRaises(OSError): configure(self.root, LAUNCHER)
        self.assert_preserved(original)
        self.assertEqual(len(descriptors), 1)
        with self.assertRaises(OSError) as caught: os.fstat(descriptors[0])
        self.assertEqual(caught.exception.errno, errno.EBADF)

    def test_replace_failure_preserves_original_and_cleans_stage(self):
        original = b'model = "example"\n'; self.prepare(original)
        with patch('os.replace', side_effect=OSError(errno.EIO, 'controlled replace failure')):
            with self.assertRaises(OSError): configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_missing_publication_failure_leaves_no_file(self):
        with patch('os.link', side_effect=OSError(errno.EIO, 'controlled publication failure')):
            with self.assertRaises(OSError): configure(self.root, LAUNCHER)
        self.assert_preserved(None)

    def test_replace_permission_failure_preserves_original(self):
        original = b'model = "example"\n'; self.prepare(original)
        with patch('os.replace', side_effect=PermissionError(errno.EACCES, 'controlled replacement denial')):
            with self.assertRaises(PermissionError): configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_temp_creation_permission_failure(self):
        for original in (b'model = "example"\n', None):
            with self.subTest(original=original):
                self.prepare(original)
                with patch('tempfile.mkstemp', side_effect=PermissionError(errno.EACCES, 'controlled creation denial')):
                    with self.assertRaises(PermissionError): configure(self.root, LAUNCHER)
                self.assert_preserved(original)

    def test_read_only_existing_is_not_replaced(self):
        original = b'model = "example"\n'; self.prepare(original); self.config.chmod(0o400)
        self.addCleanup(self.config.chmod, 0o600)
        with self.assertRaises(PermissionError): configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_read_only_duplicate_rejected_before_write_permission_check(self):
        original = b'[mcp_servers.episodic_memory]\ncommand = "example"\n'
        self.prepare(original); self.config.chmod(0o400)
        self.addCleanup(self.config.chmod, 0o600)
        with self.assertRaisesRegex(InvalidInput, 'MCP entry exists'):
            configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_mode_and_owner_preserved(self):
        for mode in (0o600, 0o640):
            with self.subTest(mode=mode):
                self.prepare(b'# caf\xc3\xa9\r\nmodel = "example"\r\n'); self.config.chmod(mode)
                before = self.config.stat()
                configure(self.root, LAUNCHER)
                after = self.config.stat()
                self.assertEqual(stat.S_IMODE(after.st_mode), mode)
                self.assertEqual((after.st_uid, after.st_gid), (before.st_uid, before.st_gid))
                self.assertTrue(self.config.read_bytes().startswith(b'# caf\xc3\xa9\r\nmodel = "example"\r\n'))
                self.assertEqual(list(self.directory.iterdir()), [self.config])

    def test_missing_file_is_private_and_repeat_rejected_unchanged(self):
        configure(self.root, LAUNCHER)
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o600)
        original = self.config.read_bytes()
        self.assertIn('episodic_memory', tomllib.loads(original.decode())['mcp_servers'])
        with self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_visible_target_is_old_until_complete_replacement(self):
        original = b'model = "example"\n'; self.prepare(original); replace = os.replace
        observed = []
        def publish(source, destination):
            observed.append(True)
            self.assertEqual(self.config.read_bytes(), original)
            staged = Path(source).read_bytes()
            self.assertTrue(staged.startswith(original))
            self.assertIn('episodic_memory', tomllib.loads(staged.decode())['mcp_servers'])
            replace(source, destination)
            self.assertEqual(self.config.read_bytes(), staged)
        with patch('os.replace', publish): configure(self.root, LAUNCHER)
        self.assertEqual(observed, [True])

    def test_detects_concurrent_content_change_before_publication(self):
        original = b'model = "example"\n'; changed = b'model = "changed"\n'
        self.prepare(original); fsync = os.fsync
        def mutate(fd):
            fsync(fd); self.config.write_bytes(changed)
        with patch('os.fsync', mutate), self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assert_preserved(changed)

    def test_detects_same_bytes_replacement_before_publication(self):
        original = b'model = "example"\n'; self.prepare(original); fsync = os.fsync
        def replace_target(fd):
            fsync(fd)
            sibling = self.root / 'replacement'; sibling.write_bytes(original); sibling.replace(self.config)
        with patch('os.fsync', replace_target), self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assert_preserved(original)

    def test_detects_concurrent_permission_change(self):
        original = b'model = "example"\n'; self.prepare(original); fsync = os.fsync
        self.addCleanup(self.config.chmod, 0o600)
        def change_mode(fd):
            fsync(fd); self.config.chmod(0o400)
        with patch('os.fsync', change_mode), self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assert_preserved(original)
        self.assertEqual(stat.S_IMODE(self.config.stat().st_mode), 0o400)

    def test_detects_symlink_replacement_before_publication(self):
        original = b'model = "example"\n'; self.prepare(original); fsync = os.fsync
        target = self.root / 'other.toml'; target.write_bytes(original)
        def replace_target(fd):
            fsync(fd); self.config.unlink(); self.config.symlink_to(target)
        with patch('os.fsync', replace_target), self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assertTrue(self.config.is_symlink()); self.assertEqual(target.read_bytes(), original)
        self.assertEqual(list(self.directory.iterdir()), [self.config])

    def test_missing_publication_does_not_clobber_racing_creator(self):
        link = os.link; other = b'model = "concurrent"\n'
        def create_then_publish(source, destination):
            self.config.write_bytes(other)
            return link(source, destination)
        with patch('os.link', create_then_publish), self.assertRaises(FileExistsError): configure(self.root, LAUNCHER)
        self.assert_preserved(other)

    def test_hardlink_and_directory_target_rejected(self):
        target = self.root / 'other.toml'; original = b'model = "example"\n'; target.write_bytes(original)
        os.link(target, self.config)
        with self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assertEqual(target.read_bytes(), original)
        self.config.unlink(); self.config.mkdir()
        with self.assertRaises(InvalidInput): configure(self.root, LAUNCHER)
        self.assertEqual(list(self.config.iterdir()), [])

    def test_cli_failure_has_no_success_output(self):
        original = b'model = "example"\n'; self.prepare(original)
        out, err = io.StringIO(), io.StringIO()
        args = ['codex_memory.py', 'setup', '--root', str(self.root), '--configure']
        with patch.object(sys, 'argv', args), patch.object(sys, 'stdout', out), patch.object(sys, 'stderr', err), writing_fault('partial'):
            result = main()
        self.assertEqual(result, 2); self.assertEqual(out.getvalue(), '')
        self.assertEqual(err.getvalue(), 'AdapterFailure\n')
        self.assert_preserved(original)

    def test_successful_replacement_retains_old_open_reader(self):
        original = b'model = "example"\n'; self.prepare(original)
        with self.config.open('rb') as reader:
            configure(self.root, LAUNCHER)
            self.assertEqual(reader.read(), original)
        self.assertIn('episodic_memory', tomllib.loads(self.config.read_text())['mcp_servers'])

    @unittest.skipUnless(resource and hasattr(resource, 'RLIMIT_FSIZE') and hasattr(signal, 'SIGXFSZ'), 'requires POSIX file-size limits')
    def test_os_file_size_limit_preserves_original_and_removes_partial_stage(self):
        original = b'model = "example"\n'; self.prepare(original)
        code = '''
import errno,resource,signal,sys
from pathlib import Path
from episodic_memory_codex import configure
resource.setrlimit(resource.RLIMIT_FSIZE,(28,28))
signal.signal(signal.SIGXFSZ,signal.SIG_IGN)
try: configure(Path(sys.argv[1]),Path(sys.argv[2]))
except OSError as e:
    assert e.errno == errno.EFBIG, e.errno
else: raise AssertionError('expected file-size error')
'''
        child = subprocess.run([sys.executable, '-c', code, str(self.root), str(LAUNCHER)], capture_output=True, timeout=10)
        self.assertEqual(child.returncode, 0, child.stderr.decode())
        self.assert_preserved(original)


if __name__ == '__main__': unittest.main()
