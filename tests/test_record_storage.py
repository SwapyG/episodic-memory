import sqlite3
from unittest.mock import patch

from episodic_memory import (
    EventInput, InvalidInput, RecordInput, RecordStore, SchemaIncompatible,
    SourceRef, StorageCorrupt, StorageFailure, Store, upgrade_to_records,
)
from record_support import RecordTest
from support import CONNECT, FaultConnection, fault_connections, sqlite_fault


class B03Storage(RecordTest):
    def legacy(self, name='legacy.db'):
        path = self.path.parent / name
        with Store(path) as store:
            store.create_project('alpha','synthetic')
            store.create_episode('alpha','early')
            events = store.append_events('alpha','early',[
                EventInput('a','instruction','Do not exceed 250 ms.'),
                EventInput('b','note','Exact é\x00text'),
            ]).events
        return path, events

    def test_v2_creation_and_reopen_no_implicit_upgrade(self):
        self.assertEqual(self.store._connection.execute('PRAGMA user_version').fetchone(),(2,))
        result=self.store.put_records('alpha',[self.item()])
        self.store.close()
        with RecordStore(self.path) as reopened:
            self.assertEqual(reopened.get_record('alpha','one'),result[0])
            reopened.check_integrity()
        before=self.path.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            Store(self.path)
        self.assertEqual(self.path.read_bytes(),before)
        legacy,events=self.legacy()
        before=legacy.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            RecordStore(legacy)
        self.assertEqual(legacy.read_bytes(),before)
        with Store(legacy) as unchanged:
            self.assertEqual(unchanged.read_events('alpha','early'),events)

    def test_explicit_upgrade_preserves_source_rows_and_behavior(self):
        path,events=self.legacy()
        upgrade_to_records(path)
        with RecordStore(path) as upgraded:
            self.assertEqual(upgraded.read_events('alpha','early'),events)
            replay=upgraded.append_events('alpha','early',[EventInput('a','instruction','Do not exceed 250 ms.')],expected_last_sequence=0)
            self.assertEqual(replay.events,(events[0],))
            upgraded.put_records('alpha',[RecordInput('memory','requirement',events[0].payload,(SourceRef(events[0].event_id),))])
            self.assertEqual(upgraded.retrieve('alpha','250')[0].record.text,events[0].payload)
            self.assertEqual(upgraded._connection.execute('PRAGMA foreign_key_check').fetchall(),[])
            upgraded.check_integrity()
        before=path.read_bytes()
        with self.assertRaises(SchemaIncompatible):
            upgrade_to_records(path)
        self.assertEqual(path.read_bytes(),before)

    def test_upgrade_backup_copy_preserves_original_v1(self):
        original, events = self.legacy()
        original_bytes = original.read_bytes()
        copy = self.path.parent / 'copy.db'
        source, target = CONNECT(original), CONNECT(copy)
        try:
            source.backup(target)
        finally:
            target.close()
            source.close()
        upgrade_to_records(copy)
        with RecordStore(copy) as upgraded:
            self.assertEqual(upgraded.read_events('alpha', 'early'), events)
            upgraded.put_records('alpha', [RecordInput('copy-record', 'fact', 'copied', (SourceRef(events[0].event_id),))])
        self.assertEqual(original.read_bytes(), original_bytes)
        with Store(original) as legacy:
            self.assertEqual(legacy.read_events('alpha', 'early'), events)
            self.assertEqual(legacy._connection.execute('PRAGMA user_version').fetchone(), (1,))

    def test_upgrade_failure_rolls_back_records_index_and_version(self):
        for index,prefix in enumerate(('CREATE TABLE supersessions','CREATE TRIGGER records_insert','COMMIT')):
            with self.subTest(prefix=prefix):
                path,events=self.legacy(f'failure{index}.db')
                with fault_connections(),patch.object(FaultConnection,'failure_prefix',prefix), \
                     patch.object(FaultConnection,'fault',sqlite_fault(sqlite3.SQLITE_IOERR)):
                    with self.assertRaises(StorageFailure):
                        upgrade_to_records(path)
                with Store(path) as reopened:
                    self.assertEqual(reopened.read_events('alpha','early'),events)
                    self.assertEqual(reopened._connection.execute('PRAGMA user_version').fetchone(),(1,))
                    self.assertEqual(reopened._connection.execute("SELECT name FROM sqlite_schema WHERE type='table' ORDER BY name").fetchall(),[('episodes',),('events',),('projects',)])
                upgrade_to_records(path)
                RecordStore(path).close()

    def test_upgrade_rejects_missing_empty_and_foreign_without_creation(self):
        missing=self.path.parent/'missing.db'
        with self.assertRaises(InvalidInput):
            upgrade_to_records(missing)
        self.assertFalse(missing.exists())
        for index,statement in enumerate((None,'CREATE TABLE other(x TEXT)', 'PRAGMA user_version=3')):
            path=self.path.parent/f'invalid{index}.db'
            c=CONNECT(path)
            if statement:
                c.execute(statement)
            c.close()
            before=path.read_bytes()
            with self.assertRaises(SchemaIncompatible):
                upgrade_to_records(path)
            self.assertEqual(path.read_bytes(),before)

    def test_schema_mismatch_and_unknown_versions_are_rejected(self):
        for index,statement in enumerate(('PRAGMA user_version=3','PRAGMA user_version=1',
                                          'PRAGMA application_id=99','ALTER TABLE records ADD COLUMN unexpected TEXT',
                                          'DROP TRIGGER records_insert')):
            with self.subTest(statement=statement):
                path=self.path.parent/f'other{index}.db'
                RecordStore(path).close()
                c=CONNECT(path,isolation_level=None)
                c.execute(statement)
                c.close()
                before=path.read_bytes()
                with self.assertRaises(SchemaIncompatible):
                    RecordStore(path)
                self.assertEqual(path.read_bytes(),before)

    def test_record_source_relation_and_commit_failure_are_atomic(self):
        self.store.put_records('alpha',[self.item('old')])
        for prefix,number in (('INSERT INTO record_sources',2),('INSERT INTO supersessions',1),
                              ("UPDATE records SET state",1),('COMMIT',1)):
            with self.subTest(prefix=prefix):
                with fault_connections(),RecordStore(self.path) as store:
                    c=store._connection
                    c.failure_prefix,c.failure_number,c.seen=prefix,number,0
                    c.fault=sqlite_fault(sqlite3.SQLITE_IOERR)
                    with self.assertRaises(StorageFailure):
                        store.put_records('alpha',[self.item('new',supersedes='old'),self.item('second')])
                    c.failure_prefix=None
                    self.assertFalse(c.in_transaction)
                    self.assertEqual(store.get_record('alpha','old').state,'active')
                    self.assertEqual([m.record.record_id for m in store.retrieve('alpha','telemetry')],['old'])
                    self.assertEqual(c.execute('SELECT COUNT(*) FROM records').fetchone(),(1,))
                    self.assertEqual(c.execute('SELECT COUNT(*) FROM record_sources').fetchone(),(1,))
                    self.assertEqual(c.execute('SELECT COUNT(*) FROM supersessions').fetchone(),(0,))
                    store.check_integrity()

    def test_fts_trigger_failure_rolls_back_canonical_record(self):
        c=self.store._connection
        c.execute("CREATE TRIGGER simulate_fault AFTER INSERT ON records BEGIN SELECT RAISE(ABORT, 'synthetic'); END")
        with self.assertRaises(StorageFailure):
            self.store.put_records('alpha',[self.item()])
        c.execute('DROP TRIGGER simulate_fault')
        self.assertEqual(c.execute('SELECT COUNT(*) FROM records').fetchone(),(0,))
        self.assertEqual(self.store.retrieve('alpha','telemetry'),())
        self.store.check_integrity()

    def test_index_and_missing_lineage_corruption_fail_closed(self):
        self.store.put_records('alpha',[self.item()])
        c=self.store._connection
        c.execute("INSERT INTO record_fts(record_fts) VALUES ('delete-all')")
        with self.assertRaises(StorageCorrupt):
            self.store.check_integrity()
        self.store.close()
        with self.assertRaises(StorageCorrupt):
            RecordStore(self.path)
        path=self.path.parent/'missing-source.db'
        with RecordStore(path) as store:
            store.create_project('p','fixture')
            store._connection.execute("INSERT INTO records VALUES ('p','orphan','fact','text','unknown','active',NULL)")
            with self.assertRaises(StorageCorrupt):
                store.check_integrity()

    def test_index_triggers_track_external_text_changes(self):
        # No public mutation API is added; exercise all defensive SQL triggers.
        self.store.put_records('alpha', [self.item()])
        c = self.store._connection
        c.execute("UPDATE records SET text='replacementword' WHERE record_id='one'")
        self.assertEqual(self.store.retrieve('alpha', 'telemetry'), ())
        self.assertEqual(self.store.retrieve('alpha', 'replacementword')[0].record.text, 'replacementword')
        self.store.check_integrity()
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute("DELETE FROM records WHERE record_id='one'")
        c.execute("DELETE FROM record_sources WHERE record_id='one'")
        c.execute("DELETE FROM records WHERE record_id='one'")
        self.assertEqual(self.store.retrieve('alpha', 'replacementword'), ())
        self.store.check_integrity()

    def test_competing_replacements_cannot_both_commit(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier
        self.store.put_records('alpha', [self.item('old')])
        barrier = Barrier(2)
        def replace_old(record_id):
            with RecordStore(self.path) as store:
                barrier.wait(timeout=5)
                try:
                    store.put_records('alpha', [self.item(record_id, supersedes='old')])
                    return 'committed'
                except InvalidInput:
                    return 'rejected'
        with ThreadPoolExecutor(max_workers=2) as executor:
            first = executor.submit(replace_old, 'first')
            second = executor.submit(replace_old, 'second')
            outcomes = [first.result(timeout=10), second.result(timeout=10)]
        self.assertEqual(sorted(outcomes), ['committed', 'rejected'])
        self.assertEqual(self.store._connection.execute('SELECT COUNT(*) FROM records').fetchone(), (2,))
        self.assertEqual(len(self.store.retrieve('alpha', 'telemetry')), 1)
        self.store.check_integrity()

    def test_state_and_relation_database_ownership(self):
        foreign=self.foreign()
        self.store.put_records('alpha',[self.item('old'),self.item('new')])
        self.store.put_records('beta',[RecordInput('foreign','fact','text',(SourceRef(foreign.event_id),))])
        c=self.store._connection
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute("INSERT INTO supersessions VALUES ('alpha','old','foreign')")
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute("INSERT INTO supersessions VALUES ('alpha','old','old')")
        c.execute("UPDATE records SET state='superseded' WHERE project_id='alpha' AND record_id='old'")
        with self.assertRaises(StorageCorrupt):
            self.store.check_integrity()
        with self.assertRaises(StorageCorrupt):
            self.store.get_record('alpha','old')
