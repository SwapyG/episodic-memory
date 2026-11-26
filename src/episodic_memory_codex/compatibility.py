"""Bounded tracked-state sampling for adapter checkpoints, not a filesystem snapshot.

Only hashes escape this module. Git metadata is trusted local repository metadata;
regular working files are opened relative to the root without following symlinks.
"""
from hashlib import sha256
import os
from pathlib import Path
import selectors
import stat
import subprocess
import time

from episodic_memory import BudgetExceeded, StorageFailure

MAX_METADATA = 2 * 1024 * 1024
MAX_PATHS = 4096
MAX_FILE_BYTES = 8 * 1024 * 1024
MAX_TOTAL_BYTES = 32 * 1024 * 1024
TIMEOUT_SECONDS = 5
UNVERIFIED = 'unverified-no-local-git-v1'


def _git(root, args, deadline):
    env = {'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
           'GIT_OPTIONAL_LOCKS': '0', 'LC_ALL': 'C'}
    with subprocess.Popen(['git', '-C', str(root), *args], env=env, stdout=subprocess.PIPE,
                          stderr=subprocess.DEVNULL) as proc:
        try:
            output = bytearray()
            with selectors.DefaultSelector() as selector:
                selector.register(proc.stdout, selectors.EVENT_READ)
                while True:
                    remaining = deadline - time.monotonic()
                    if remaining <= 0 or not selector.select(remaining):
                        raise StorageFailure('repository sampling timed out')
                    block = os.read(proc.stdout.fileno(), min(65536, MAX_METADATA + 1 - len(output)))
                    if not block:
                        break
                    output.extend(block)
                    if len(output) > MAX_METADATA:
                        raise BudgetExceeded('repository metadata limit')
            if proc.wait(timeout=max(0.001, deadline - time.monotonic())) != 0:
                raise StorageFailure('repository metadata unavailable')
            return bytes(output)
        finally:
            if proc.poll() is None:
                proc.kill()
                proc.wait()


def _paths(tree, index):
    paths = set()
    for data, is_index in ((tree, False), (index, True)):
        for row in data.split(b'\0'):
            if not row:
                continue
            metadata, name = row.split(b'\t', 1)
            mode, middle, last = metadata.split(b' ')
            if mode not in (b'100644', b'100755') or (last != b'0' if is_index else middle != b'blob'):
                raise StorageFailure('unsupported tracked entry')
            parts = name.split(b'/')
            if any(part in (b'', b'.', b'..', b'.git') for part in parts) or name.startswith(b'/'):
                raise StorageFailure('unsafe tracked path')
            paths.add(name)
            if len(paths) > MAX_PATHS:
                raise BudgetExceeded('tracked path limit')
    return sorted(paths)


def _open_file(root, name):
    """No symlink traversal, including parent components; missing paths are deletions."""
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        parts = name.split(b'/')
        for part in parts[:-1]:
            next_directory = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = next_directory
        return os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    finally:
        os.close(directory)


def _identity(value):
    return (value.st_dev, value.st_ino, value.st_mode, value.st_size, value.st_mtime_ns, value.st_ctime_ns)


def tracked_state(root: Path, head: str) -> str:
    """HEAD/index identity plus raw tracked contents/absence; excludes untracked files.

    Repeated metadata/stat checks catch some concurrent edits, not every race.
    No Git hooks, diff/textconv filters or working-tree normalization are executed.
    Non-Git roots retain explicitly weak compatibility. Linked worktrees, symlinks,
    gitlinks and unmerged entries are unsupported and fail closed.
    """
    try:
        marker = root / '.git'
        if not marker.exists() and not marker.is_symlink():
            return UNVERIFIED
        if marker.is_symlink() or not marker.is_dir():
            raise StorageFailure('unsupported Git metadata layout')
        deadline = time.monotonic() + TIMEOUT_SECONDS
        tree_args = ['ls-tree', '-rz', '--full-tree', 'HEAD']
        index_args = ['ls-files', '--stage', '-z']
        tree = _git(root, tree_args, deadline)
        index = _git(root, index_args, deadline)
        digest = sha256(b'codex-tracked-state-v1\0')
        def frame(data):
            digest.update(len(data).to_bytes(8, 'big'))
            digest.update(data)
        frame(head.encode('ascii')); frame(tree); frame(index)
        total = 0
        for name in _paths(tree, index):
            if time.monotonic() >= deadline:
                raise StorageFailure('repository sampling timed out')
            frame(name)
            try:
                fd = _open_file(root, name)
            except FileNotFoundError:
                frame(b'absent')
                continue
            with os.fdopen(fd, 'rb') as stream:
                before = os.fstat(stream.fileno())
                if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
                    raise StorageFailure('unsupported tracked file')
                if before.st_size > MAX_FILE_BYTES:
                    raise BudgetExceeded('tracked file limit')
                content = sha256(); size = 0
                while block := stream.read(65536):
                    size += len(block); total += len(block)
                    if size > MAX_FILE_BYTES or total > MAX_TOTAL_BYTES:
                        raise BudgetExceeded('tracked bytes limit')
                    if time.monotonic() >= deadline:
                        raise StorageFailure('repository sampling timed out')
                    content.update(block)
                if _identity(before) != _identity(os.fstat(stream.fileno())):
                    raise StorageFailure('tracked file changed while sampling')
                frame(b'executable' if before.st_mode & 0o111 else b'regular')
                frame(content.digest())
        if (_git(root, tree_args, deadline) != tree or _git(root, index_args, deadline) != index
                or _git(root, ['rev-parse', '--verify', 'HEAD'], deadline).strip().decode('ascii') != head):
            raise StorageFailure('repository changed while sampling')
        return 'git-tracked-v1:' + digest.hexdigest()
    except (OSError, ValueError, UnicodeError, subprocess.TimeoutExpired):
        raise StorageFailure('repository compatibility unavailable') from None
