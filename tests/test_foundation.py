import dataclasses
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from episodic_memory import (
    BudgetExceeded, CapabilityMissing, Config, EventInput, InvalidInput,
    ProjectMismatch, SchemaIncompatible, StorageFailure, Store,
)
from episodic_memory import _database
from support import CONNECT, FaultConnection, StoreTest, fault_connections, sqlite_fault


class A01Capabilities(unittest.TestCase):
    def test_real_capability(self):
        python, sqlite = _database.capabilities()
        self.assertGreaterEqual(tuple(map(int, python.split('.')[:2])), (3, 12))
        self.assertEqual(sqlite, sqlite3.sqlite_version)

    def test_missing_fts_before_database_creation(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
            path = Path(directory) / 'never.db'
            with patch('episodic_memory._database.sqlite3.connect',
                       side_effect=sqlite3.OperationalError('no such module: fts5')):
                with self.assertRaises(CapabilityMissing):
                    Store(path)
            self.assertFalse(path.exists())

    def test_unsupported_python_before_database_creation(self):
        with tempfile.TemporaryDirectory(dir=Path.cwd()) as directory:
            path = Path(directory) / 'never.db'
            with patch('episodic_memory._database.sys.version_info', (3, 11, 0)):
                with self.assertRaises(CapabilityMissing):
                    Store(path)
            self.assertFalse(path.exists())


class A02Schema(StoreTest):
    def test_initialization_and_reopen(self):
        original = self.store.append_events('alpha', 'early', [EventInput('one', 'note', 'exact')])
        self.store.close()
        with Store(self.path) as reopened:
            self.assertEqual(reopened.read_events('alpha', 'early'), original.events)
        self.assertEqual(self.sql('PRAGMA application_id'), [(0x45504D31,)])
        self.assertEqual(self.sql('PRAGMA user_version'), [(1,)])
        self.assertEqual(self.sql("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name"),
                         [('episodes',), ('events',), ('projects',)])
        self.assertEqual(self.sql('PRAGMA integrity_check'), [('ok',)])
        self.assertEqual(self.sql('PRAGMA foreign_key_check'), [])

    def test_reject_versions_identity_and_foreign_schema_without_mutation(self):
        for index, statement in enumerate((
            'PRAGMA user_version=0', 'PRAGMA user_version=2',
            'PRAGMA application_id=123', 'ALTER TABLE events ADD COLUMN extra TEXT',
            'CREATE TRIGGER unexpected AFTER INSERT ON projects BEGIN SELECT 1; END',
        )):
            with self.subTest(statement=statement):
                path = self.path.parent / f'other{index}.db'
                Store(path).close()
                c = CONNECT(path)
                c.execute(statement)
                c.commit()
                c.close()
                before = path.read_bytes()
                with self.assertRaises(SchemaIncompatible):
                    Store(path)
                self.assertEqual(path.read_bytes(), before)
        foreign = self.path.parent / 'foreign.db'
        c = CONNECT(foreign)
        c.execute('CREATE TABLE precious(value TEXT)')
        c.execute('INSERT INTO precious VALUES (?)', ('retain me',))
        c.commit()
        c.close()
        before = foreign.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            Store(foreign)
        self.assertEqual(foreign.read_bytes(), before)
        c = CONNECT(foreign)
        self.assertEqual(c.execute('PRAGMA journal_mode').fetchone(), ('delete',))
        c.close()

    def test_foreign_name_resembling_sqlite_prefix_is_not_hidden(self):
        path = self.path.parent / 'foreign-prefix.db'
        c = CONNECT(path)
        c.execute('CREATE TABLE sqliteXprivate(value TEXT)')
        c.close()
        before = path.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            Store(path)
        self.assertEqual(path.read_bytes(), before)

    def test_missing_constraint_rejected_despite_matching_version(self):
        path = self.path.parent / 'missing-constraint.db'
        with Store(path):
            pass
        c = CONNECT(path)
        event_sql = c.execute("SELECT sql FROM sqlite_schema WHERE name='events'").fetchone()[0]
        c.execute('DROP TABLE events')
        c.execute(event_sql.replace('CHECK(length(CAST(payload AS BLOB)) <= 65536)', ''))
        c.close()
        before = path.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            Store(path)
        self.assertEqual(path.read_bytes(), before)

    def test_api_version_rejected_without_creation(self):
        for version in (0, 2, True, '1', 1.0):
            with self.subTest(version=version):
                path = self.path.parent / 'never.db'
                with self.assertRaises(SchemaIncompatible):
                    Store(path, api_version=version)
                self.assertFalse(path.exists())

    def test_initialization_failure_rolls_back_schema_and_identifiers(self):
        path = self.path.parent / 'init-fail.db'
        with fault_connections(), patch.object(FaultConnection, 'failure_prefix', 'CREATE TABLE episodes'), \
                patch.object(FaultConnection, 'fault', sqlite_fault(sqlite3.SQLITE_IOERR)):
            with self.assertRaises(StorageFailure):
                Store(path)
        c = CONNECT(path)
        self.assertEqual(c.execute('SELECT name FROM sqlite_schema').fetchall(), [])
        self.assertEqual(c.execute('PRAGMA user_version').fetchone(), (0,))
        self.assertEqual(c.execute('PRAGMA application_id').fetchone(), (0,))
        c.close()
        Store(path).close()

    def test_missing_connection_capability(self):
        class NoForeignKeys(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                if sql == 'PRAGMA foreign_keys=ON':
                    return super().execute('PRAGMA foreign_keys=OFF')
                return super().execute(sql, parameters)
        def connect(*args, **kwargs):
            if args[0] != ':memory:':
                kwargs['factory'] = NoForeignKeys
            return CONNECT(*args, **kwargs)
        with patch('episodic_memory._database.sqlite3.connect', side_effect=connect):
            with self.assertRaises(CapabilityMissing):
                Store(self.path.parent / 'no-fk.db')


class A03Ownership(StoreTest):
    def test_project_episode_idempotence_and_identity(self):
        before = self.sql('SELECT * FROM projects')
        self.store.create_project('alpha', 'synthetic:alpha')
        self.store.create_episode('alpha', 'early')
        self.assertEqual(self.sql('SELECT * FROM projects'), before)
        self.assertEqual(len(self.sql('SELECT * FROM episodes')), 1)
        with self.assertRaises(InvalidInput):
            self.store.create_project('alpha', 'different')
        with self.assertRaises(InvalidInput):
            self.store.create_episode('unknown', 'early')

    def test_invalid_ids(self):
        for value in ('', 'a/b', 'a b', '_first', 'é', 'a'*129, None, 1, 'x\n'):
            with self.subTest(value=value):
                with self.assertRaises(InvalidInput):
                    self.store.create_project(value, 'fixture')
                with self.assertRaises(InvalidInput):
                    self.store.create_episode('alpha', value)
        self.store.create_project('Z'*128, 'fixture')
        self.store.create_project('Case', 'fixture')
        self.store.create_project('case', 'fixture')

    def test_scoped_episodes_and_reads(self):
        self.store.create_project('beta', 'synthetic:beta')
        self.store.create_episode('beta', 'foreign-only')
        item = EventInput('same-key', 'instruction', 'Do not exceed 17.')
        with self.assertRaises(ProjectMismatch):
            self.store.append_events('alpha', 'foreign-only', [item])
        with self.assertRaises(ProjectMismatch):
            self.store.read_events('alpha', 'foreign-only')
        with self.assertRaises(InvalidInput):
            self.store.append_events('alpha', 'missing', [item])
        self.store.create_episode('beta', 'early')
        alpha = self.store.append_events('alpha', 'early', [item]).events[0]
        beta = self.store.append_events('beta', 'early', [dataclasses.replace(item, payload='999')]).events[0]
        self.assertEqual((alpha.sequence, beta.sequence), (1, 1))
        self.assertEqual(self.store.read_events('alpha', 'early'), (alpha,))
        self.assertEqual(self.store.read_events('beta', 'early'), (beta,))
        self.store.create_episode('alpha', 'later')
        later = self.store.append_events('alpha', 'later', [item]).events[0]
        self.assertEqual(later.sequence, 1)
        self.assertNotEqual(later.event_id, alpha.event_id)

    def test_database_enforced_foreign_keys_and_constraints(self):
        c = self.store._connection
        self.assertEqual(c.execute('PRAGMA foreign_keys').fetchone(), (1,))
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute("INSERT INTO episodes VALUES ('missing','e','time')")
        self.store.create_project('beta', 'fixture')
        self.store.create_episode('beta', 'foreign')
        item = self.store.append_events('alpha', 'early', [EventInput('key', 'note', '')]).events[0]
        values = list(dataclasses.astuple(item))
        values[1], values[2], values[4] = 'foreign', 'b'*32, 'other'
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute('INSERT INTO events VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)', values)
        for column, value in (('sequence', 0), ('sequence', 1.5), ('kind', 'bad'),
                              ('payload', 'x'*65537), ('schema_version', 2), ('payload_hash', 'bad')):
            with self.subTest(column=column):
                with self.assertRaises(sqlite3.IntegrityError):
                    c.execute(f'UPDATE events SET {column}=?', (value,))
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute("DELETE FROM episodes WHERE project_id='alpha'")
        self.assertEqual(self.store.read_events('alpha', 'early'), (item,))


class A04Limits(StoreTest):
    def test_unicode_hash_and_timestamp_roundtrip(self):
        import hashlib
        item = EventInput('exact', 'instruction', 'Do not exceed 250 ms. é e\u0301 😀\x00',
                          'fixture:line-1', '2026-11-17T01:02:03.000004Z', 'dirty:abc')
        event = self.store.append_events('alpha', 'early', [item]).events[0]
        self.assertEqual(event.payload, item.payload)
        self.assertEqual(event.payload_hash, hashlib.sha256(item.payload.encode()).hexdigest())
        self.assertEqual(event.schema_version, 1)
        self.assertEqual(event.source_ref, item.source_ref)
        self.assertEqual(event.observed_at, item.observed_at)
        self.assertEqual(event.repository_fingerprint, item.repository_fingerprint)
        self.assertRegex(event.ingested_at, r'^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}Z$')
        self.assertRegex(event.event_id, r'^[0-9a-f]{32}$')
        self.assertEqual(self.store.read_events('alpha', 'early'), (event,))

    def test_payload_limits(self):
        for size in (0, 65535, 65536):
            with self.subTest(size=size):
                event = self.store.append_events('alpha', 'early', [EventInput(f'p{size}', 'note', 'x'*size)]).events[0]
                self.assertEqual(len(event.payload.encode()), size)
        self.store.append_events('alpha', 'early', [EventInput('multi', 'note', 'é'*32768)])
        for payload in ('x'*65537, 'é'*32768+'x'):
            with self.assertRaises(BudgetExceeded):
                self.store.append_events('alpha', 'early', [EventInput('oversize', 'note', payload)])
        for payload in ('\ud800', b'bytes', 17, None):
            with self.assertRaises(InvalidInput):
                self.store.append_events('alpha', 'early', [EventInput('bad', 'note', payload)])
        self.assertEqual(len(self.store.read_events('alpha', 'early')), 4)

    def test_batch_boundaries_and_invalid_last_item(self):
        for count in (1, 99, 100):
            items = [EventInput(f'b{count}-{i}', 'note', '') for i in range(count)]
            self.assertEqual(len(self.store.append_events('alpha', 'early', items).events), count)
        with self.assertRaises(InvalidInput):
            self.store.append_events('alpha', 'early', [])
        with self.assertRaises(BudgetExceeded):
            self.store.append_events('alpha', 'early', [EventInput(str(i), 'note', '') for i in range(101)])
        before = self.sql('SELECT COUNT(*) FROM events')
        with self.assertRaises(InvalidInput):
            self.store.append_events('alpha', 'early', [EventInput('new', 'note', ''), EventInput('bad', 'wrong', '')])
        self.assertEqual(self.sql('SELECT COUNT(*) FROM events'), before)
        with self.assertRaises(InvalidInput):
            self.store.append_events('alpha', 'early', iter([EventInput('n', 'note', '')]))

    def test_config_boundaries_unknown_and_lower_overrides(self):
        for name, low, high in (('max_event_bytes', 1, 65536), ('max_batch_events', 1, 100), ('busy_timeout_ms', 0, 3000)):
            for value in (low, high):
                with self.subTest(name=name, value=value):
                    self.assertEqual(getattr(Config.from_mapping({name: value}), name), value)
            for value in (low-1, high+1, True, 1.5, '1', None):
                with self.subTest(name=name, value=value):
                    with self.assertRaises(InvalidInput):
                        Config.from_mapping({name: value})
        with self.assertRaises(InvalidInput):
            Config.from_mapping({'unknown': 1})
        with self.assertRaises(InvalidInput):
            Config.from_mapping([])
        with self.assertRaises(InvalidInput):
            Store(self.path, config={'max_event_bytes': 1})
        with Store(self.path, config=Config(1, 1, 0)) as limited:
            limited.append_events('alpha', 'early', [EventInput('small', 'note', 'x')])
            with self.assertRaises(BudgetExceeded):
                limited.append_events('alpha', 'early', [EventInput('large', 'note', 'é')])
            with self.assertRaises(BudgetExceeded):
                limited.append_events('alpha', 'early', [EventInput('a', 'note', ''), EventInput('b', 'note', '')])
        original = EventInput('bigger', 'note', 'ab')
        self.store.append_events('alpha', 'early', [original])
        with Store(self.path, config=Config(max_event_bytes=1)) as limited:
            with self.assertRaises(BudgetExceeded):
                limited.append_events('alpha', 'early', [original])

    def test_metadata_and_sequence_validation(self):
        valid = EventInput('base', 'note', '')
        for changes, error in (
            ({'source_ref':'x'*1025}, BudgetExceeded),
            ({'repository_fingerprint':'x'*257}, BudgetExceeded),
            ({'repository_fingerprint':''}, InvalidInput),
            ({'source_ref':17}, InvalidInput),
            ({'observed_at':'2026-02-30T00:00:00.000000Z'}, InvalidInput),
            ({'observed_at':'2026-11-17T00:00:00Z'}, InvalidInput),
            ({'observed_at':'2026-11-17T00:00:00.000000+00:00'}, InvalidInput),
            ({'schema_version':2}, SchemaIncompatible),
            ({'schema_version':True}, SchemaIncompatible),
        ):
            with self.subTest(changes=changes):
                with self.assertRaises(error):
                    self.store.append_events('alpha', 'early', [dataclasses.replace(valid, **changes)])
        self.store.append_events('alpha', 'early', [dataclasses.replace(valid, source_ref='x'*1024, repository_fingerprint='x'*256)])
        for value in (-1, True, 1.0, '1', 2**63):
            with self.assertRaises(InvalidInput):
                self.store.append_events('alpha', 'early', [valid], expected_last_sequence=value)
        for identity, error in (('', InvalidInput), ('x'*1025, BudgetExceeded), ('\ud800', InvalidInput)):
            with self.assertRaises(error):
                self.store.create_project('other', identity)
        self.store.create_project('max', 'x'*1024)

    def test_read_page_bounds_and_closed_store(self):
        self.store.append_events('alpha', 'early', [EventInput(str(i), 'note', '') for i in range(3)])
        self.assertEqual([e.sequence for e in self.store.read_events('alpha', 'early', limit=2)], [1, 2])
        self.assertEqual([e.sequence for e in self.store.read_events('alpha', 'early', after_sequence=2)], [3])
        for value in (0, 101, True, '1'):
            with self.assertRaises(InvalidInput):
                self.store.read_events('alpha', 'early', limit=value)
        self.store.close()
        self.store.close()
        with self.assertRaises(InvalidInput):
            self.store.read_events('alpha', 'early')
