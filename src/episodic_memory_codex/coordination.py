"""Cooperative project-root leases; no lock files or process termination."""
import argparse
from functools import wraps
import os
from pathlib import Path
import sys
try:
    import fcntl
except ImportError:
    fcntl = None

from episodic_memory import CheckpointStore, CapabilityMissing, InvalidInput, StorageBusy, StorageFailure, MemoryRuntimeError
from .inspection import InspectionStore


class ProjectLease:
    def __init__(self, root, *, exclusive=False):
        self.fd = None
        if fcntl is None or not all(hasattr(os, name) for name in ('O_NOFOLLOW', 'O_DIRECTORY')):
            raise CapabilityMissing('project leases require POSIX directory locks')
        path = Path(os.path.abspath(root))
        if any(p.is_symlink() for p in (path, *path.parents)):
            raise InvalidInput('symlink project path rejected')
        try:
            self.fd = os.open(path, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            fcntl.flock(self.fd, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        except BlockingIOError:
            self.close()
            raise StorageBusy('project maintenance conflict') from None
        except OSError:
            self.close()
            raise StorageFailure('project lease unavailable') from None

    def close(self):
        if self.fd is not None:
            os.close(self.fd); self.fd = None

    def __enter__(self): return self
    def __exit__(self, *args): self.close()


def shared_operation(function):
    @wraps(function)
    def wrapped(self, *args, **kwargs):
        with ProjectLease(self.root):
            return function(self, *args, **kwargs)
    return wrapped


class _LeasedConnection:
    def __init__(self, path, lease):
        self._lease = lease
        try: super().__init__(path)
        except BaseException:
            lease.close()
            raise

    def close(self):
        super().close()
        self._lease.close()  # A failed close must retain exclusion.


class LeasedStore(_LeasedConnection, CheckpointStore):
    """Existing writable connection with a lifetime shared lease."""


class LeasedInspectionStore(_LeasedConnection, InspectionStore):
    """Existing read-only connection with a lifetime shared lease."""


def launcher_main(main):
    """Lease the configured source-launcher's entire STDIO server lifetime.

    Direct package-level serve() users must arrange their own lifetime lease;
    Adapter connections/setup still participate independently.
    """
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('command', nargs='?')
    parser.add_argument('--root', default='.')
    args, _ = parser.parse_known_args()
    try:
        if args.command == 'serve':
            with ProjectLease(args.root): return main()
        return main()
    except MemoryRuntimeError as error:
        print(type(error).__name__, file=sys.stderr)
        return 2
