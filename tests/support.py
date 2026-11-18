"""Synthetic fixtures; no production schema constants reused in assertions."""

from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from episodic_memory import Store

CONNECT = sqlite3.connect


class StoreTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='.p1a-test-', dir=Path.cwd())
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'events.db'
        self.store = Store(self.path)
        self.addCleanup(self.store.close)
        self.store.create_project('alpha', 'synthetic:alpha')
        self.store.create_episode('alpha', 'early')

    def sql(self, query, parameters=()):
        connection = CONNECT(self.path, isolation_level=None)
        try:
            return connection.execute(query, parameters).fetchall()
        finally:
            connection.close()


def sqlite_fault(code):
    error = sqlite3.OperationalError('synthetic storage fault')
    error.sqlite_errorcode = code
    return error


class FaultConnection(sqlite3.Connection):
    """Inject once at a SQL boundary; all other operations use real SQLite."""

    failure_prefix = None
    failure_number = 1
    seen = 0
    fault = None
    fail_rollback = False

    def execute(self, sql, parameters=()):
        if self.fail_rollback and sql == 'ROLLBACK':
            raise sqlite_fault(sqlite3.SQLITE_IOERR)
        if self.failure_prefix and sql.startswith(self.failure_prefix):
            self.seen += 1
            if self.seen == self.failure_number:
                raise self.fault
        return super().execute(sql, parameters)


def fault_connections():
    def connect(*args, **kwargs):
        if args[0] != ':memory:':
            kwargs['factory'] = FaultConnection
        return CONNECT(*args, **kwargs)
    return patch('episodic_memory._database.sqlite3.connect', side_effect=connect)
