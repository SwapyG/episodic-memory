"""Explicit owner maintenance for quiescent, checkpointed project stores.

No MCP reset tool, recovery, recursive deletion, restoration or implicit setup.
"""
import argparse
from hashlib import sha256
import os
from pathlib import Path
import re
import sqlite3
import stat

from episodic_memory import (BudgetExceeded, CapabilityMissing, InvalidInput,
    MemoryRuntimeError, ProjectMismatch, SchemaIncompatible, StorageBusy)
from episodic_memory import _checkpoint_database as schema
from . import Adapter, DB_RELATIVE, encoded
from .coordination import ProjectLease, fcntl

NAMES = ('memory.db-wal', 'memory.db-shm', 'memory.db-journal', 'memory.db')
MAX_FILE_BYTES = 64 * 1024 * 1024


def signature(info):
    return (info.st_dev, info.st_ino, info.st_mode, info.st_uid, info.st_gid,
            info.st_nlink, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


class Anchors:
    def __init__(self, root, lease):
        self.fds = []; self.links = []; self.owner_fds = set(); self.store = None
        try:
            fd = os.open('/', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            self.fds.append(fd)
            parts = root.parts[1:]
            for index, name in enumerate((*parts, '.local', 'episodic-memory')):
                parent = fd
                try: fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
                except FileNotFoundError:
                    if index >= len(parts): return
                    raise
                self.fds.append(fd); self.links.append((parent, name, fd))
                info = os.fstat(fd)
                if index >= len(parts) - 1:
                    self.owner_fds.add(fd)
                    if info.st_uid != os.geteuid() or info.st_mode & 0o022:
                        raise InvalidInput('owner-controlled directories required')
                if index == len(parts) - 1:
                    locked = os.fstat(lease.fd)
                    if (info.st_dev, info.st_ino) != (locked.st_dev, locked.st_ino):
                        raise InvalidInput('project directory changed')
            self.store = fd
            self.validate()
        except BaseException:
            self.close()
            raise

    def validate(self):
        for parent, name, fd in self.links:
            current = os.stat(name, dir_fd=parent, follow_symlinks=False)
            held = os.fstat(fd)
            if not stat.S_ISDIR(current.st_mode) or (current.st_dev, current.st_ino) != (held.st_dev, held.st_ino):
                raise InvalidInput('directory identity changed')
            if fd in self.owner_fds and (held.st_uid != os.geteuid() or held.st_mode & 0o022):
                raise InvalidInput('directory ownership or permissions changed')

    def identities(self):
        return [(s.st_dev, s.st_ino, s.st_mode, s.st_uid, s.st_gid)
                for s in (os.fstat(fd) for fd in self.fds)]

    def close(self):
        for fd in reversed(self.fds): os.close(fd)
        self.fds = []


def present(anchors):
    if anchors.store is None: return []
    names = []
    for name in NAMES:
        try: os.stat(name, dir_fd=anchors.store, follow_symlinks=False)
        except FileNotFoundError: continue
        names.append(name)
    return names


def collect(anchors, targets):
    for name in present(anchors):
        before = os.stat(name, dir_fd=anchors.store, follow_symlinks=False)
        if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                or before.st_uid != os.geteuid()):
            raise InvalidInput('unsafe store artifact')
        if before.st_size > MAX_FILE_BYTES: raise BudgetExceeded('store artifact limit')
        flags = os.O_RDWR if name == 'memory.db' else os.O_RDONLY
        fd = os.open(name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=anchors.store)
        targets[name] = {'fd': fd, 'identity': signature(before)}
        if signature(os.fstat(fd)) != signature(before): raise InvalidInput('store artifact changed')
        digest = sha256(); length = 0
        while chunk := os.read(fd, 1024 * 1024):
            length += len(chunk)
            if length > MAX_FILE_BYTES: raise BudgetExceeded('store artifact limit')
            digest.update(chunk)
        targets[name]['sha256'] = digest.hexdigest()
        os.lseek(fd, 0, os.SEEK_SET)


def validate_targets(anchors, targets, removed=()):
    anchors.validate()
    expected = [name for name in NAMES if name in targets and name not in removed]
    if present(anchors) != expected: raise InvalidInput('store artifact set changed')
    for name in expected:
        item = targets[name]
        if (signature(os.stat(name, dir_fd=anchors.store, follow_symlinks=False)) != item['identity']
                or signature(os.fstat(item['fd'])) != item['identity']):
            raise InvalidInput('store artifact identity changed')


def check_layout(targets):
    if 'memory.db' not in targets:
        if targets: raise InvalidInput('orphan sidecars require owner review')
        return
    wal = targets.get('memory.db-wal'); shm = targets.get('memory.db-shm')
    if wal and os.fstat(wal['fd']).st_size != 0:
        raise InvalidInput('nonempty WAL requires separate checkpoint review')
    if shm and (wal is None or os.fstat(shm['fd']).st_size < 32768
                or os.fstat(shm['fd']).st_size % 32768):
        raise InvalidInput('ambiguous shared-memory layout')
    journal = targets.get('memory.db-journal')
    if journal and os.fstat(journal['fd']).st_size:
        if os.pread(journal['fd'], 28, 0) != b'\0' * 28:
            raise InvalidInput('journal recovery requires separate owner review')


def lock_sqlite(main):
    try: fcntl.lockf(main['fd'], fcntl.LOCK_EX | fcntl.LOCK_NB, 0, 0)
    except BlockingIOError:
        raise StorageBusy('SQLite connection conflict') from None


def unlink_artifact(name, directory_fd):
    if name not in NAMES: raise InvalidInput('out-of-scope artifact')
    os.unlink(name, dir_fd=directory_fd)


def verify_store(adapter, targets):
    main = targets['memory.db']
    lock_sqlite(main)
    steps = 0
    def progress():
        nonlocal steps
        steps += 1000
        return int(steps >= 5_000_000)
    # Only checkpointed main files are admitted; immutable avoids sidecar writes.
    connection = sqlite3.connect(adapter.path.as_uri() + '?mode=ro&immutable=1', uri=True)
    try:
        connection.set_progress_handler(progress, 1000)
        if schema.schema_state(connection): raise SchemaIncompatible('initialized schema 3 required')
        if connection.execute('SELECT project_id FROM projects ORDER BY project_id LIMIT 2').fetchall() != [(adapter.project,)]:
            raise ProjectMismatch('single selected project required')
    except sqlite3.Error:
        if steps >= 5_000_000: raise BudgetExceeded('reset validation work limit') from None
        raise
    finally: connection.close()
    # POSIX process locks can be released by closing another descriptor for this inode.
    lock_sqlite(main)


def maintain(root, *, confirm=None, quiescent=False):
    result = {'format_version': 1, 'project_id': None, 'database': str(DB_RELATIVE), 'status': 'refused',
              'attempted': [], 'removed': [], 'remaining': None,
              'may_be_incomplete': None, 'action': 'Stop adapters and review the selected store; do not assume reset succeeded.'}
    anchors = None; targets = {}; lease = None
    try:
        if '..' in Path(root).parts: raise InvalidInput('parent traversal rejected')
        if os.unlink not in os.supports_dir_fd or not hasattr(os, 'pread'):
            raise CapabilityMissing('anchored POSIX reset required')
        adapter = Adapter(root); result['project_id'] = adapter.project
        if confirm is not None:
            if type(confirm) is not str or re.fullmatch('[0-9a-f]{64}', confirm) is None:
                raise InvalidInput('invalid confirmation')
            if quiescent is not True: raise InvalidInput('owner quiescence attestation required')
        lease = ProjectLease(adapter.root, exclusive=True)
        anchors = Anchors(adapter.root, lease)
        collect(anchors, targets); check_layout(targets)
        if not targets:
            if confirm is not None: raise InvalidInput('confirmation target no longer present')
            result.update(status='already_absent', remaining=[], may_be_incomplete=False,
                          action='No store exists; setup is a separate explicit operation.')
            return result
        verify_store(adapter, targets)
        validate_targets(anchors, targets)
        identity = {'format_version': 1, 'project_id': adapter.project,
                    'directories': anchors.identities(), 'artifacts': [
                        {'name': name, 'identity': targets[name]['identity'], 'sha256': targets[name]['sha256']}
                        for name in NAMES if name in targets]}
        token = sha256(encoded(identity)).hexdigest()
        if confirm is None:
            result.update(status='preview', remaining=present(anchors), confirmation=token, may_be_incomplete=False,
                artifacts=[{'name': name, 'bytes': os.fstat(targets[name]['fd']).st_size,
                            'sha256': targets[name]['sha256']} for name in NAMES if name in targets],
                action='Stop all users, review this target, then explicitly confirm with --quiescent. Backups and other copies remain.')
            return result
        if confirm != token: raise InvalidInput('confirmation target changed')
        for name in NAMES:
            if name not in targets: continue
            validate_targets(anchors, targets, result['removed'])
            result['attempted'].append(name)
            unlink_artifact(name, anchors.store)
            result['removed'].append(name)
        anchors.validate()
        remaining = present(anchors)
        if remaining: raise InvalidInput('artifacts appeared during reset')
        result.update(status='completed', remaining=[], may_be_incomplete=False,
            action='Selected active artifacts are absent now. Backups and other copies remain; setup is separate. This is not secure erasure.')
        return result
    except (MemoryRuntimeError, OSError, sqlite3.Error, ValueError, TypeError) as error:
        result['status'] = 'partial_failure' if result['removed'] else 'refused'
        result['may_be_incomplete'] = True if result['removed'] else None
        result['error'] = type(error).__name__ if isinstance(error, MemoryRuntimeError) else 'StorageFailure'
        if anchors is not None:
            try:
                anchors.validate(); result['remaining'] = present(anchors)
            except (MemoryRuntimeError, OSError): result['remaining'] = None
        return result
    finally:
        for item in targets.values(): os.close(item['fd'])
        if anchors is not None: anchors.close()
        if lease is not None: lease.close()


def main():
    parser = argparse.ArgumentParser(description='Owner-only checkpointed-store reset; default preview, never secure erasure.')
    parser.add_argument('--root', type=Path, required=True)
    parser.add_argument('--confirm')
    parser.add_argument('--quiescent', action='store_true', help='Attest all store users are stopped and paths will not be concurrently changed.')
    args = parser.parse_args()
    result = maintain(args.root, confirm=args.confirm, quiescent=args.quiescent)
    print(encoded(result).decode())
    return 3 if result['status'] == 'partial_failure' else (2 if result['status'] == 'refused' else 0)


if __name__ == '__main__':
    raise SystemExit(main())
