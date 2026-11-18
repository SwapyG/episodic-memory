import dataclasses
import sqlite3
import subprocess
import sys
from unittest.mock import patch

from episodic_memory import (
    EventInput, IdempotencyConflict, InvalidInput, SequenceConflict,
    StorageBusy, StorageCorrupt, StorageFailure, Store,
)
from support import CONNECT, FaultConnection, StoreTest, fault_connections, sqlite_fault


class A05Idempotency(StoreTest):
    def test_replay_stable_after_later_appends_and_reopen(self):
        items = [EventInput('one', 'note', 'one'), EventInput('two', 'instruction', 'Do not send.')]
        first = self.store.append_events('alpha', 'early', items, expected_last_sequence=0)
        self.store.append_events('alpha', 'early', [EventInput('three', 'note', 'later')])
        self.assertEqual(self.store.append_events('alpha', 'early', items, expected_last_sequence=0), first)
        self.store.close()
        with Store(self.path) as reopened:
            self.assertEqual(reopened.append_events('alpha', 'early', items), first)
            subset = reopened.append_events('alpha', 'early', items[1:])
            self.assertEqual(subset.events, first.events[1:])
            self.assertEqual(subset.last_sequence, 2)
            self.assertEqual(len(reopened.read_events('alpha', 'early')), 3)

    def test_conflicting_fields_and_atomic_mixed_batch(self):
        item = EventInput('same', 'note', 'original')
        self.store.append_events('alpha', 'early', [item])
        for change in ({'payload':'changed'}, {'kind':'result'}, {'source_ref':'new'},
                       {'observed_at':'2020-01-01T00:00:00.000000Z'}, {'repository_fingerprint':'new'}):
            with self.subTest(change=change):
                with self.assertRaises(IdempotencyConflict):
                    self.store.append_events('alpha', 'early', [EventInput('new', 'note', ''), dataclasses.replace(item, **change)])
                self.assertEqual(len(self.store.read_events('alpha', 'early')), 1)
        with self.assertRaises(InvalidInput):
            self.store.append_events('alpha', 'early', [item, item])

    def test_mixed_replay_new_sequence_and_request_order(self):
        one, two, three = [EventInput(str(i), 'note', str(i)) for i in (1, 2, 3)]
        first = self.store.append_events('alpha', 'early', [one])
        mixed = self.store.append_events('alpha', 'early', [two, one, three], expected_last_sequence=1)
        self.assertEqual([e.sequence for e in mixed.events], [2, 1, 3])
        self.assertEqual(mixed.events[1], first.events[0])
        self.assertEqual(mixed.last_sequence, 3)
        self.assertEqual(self.store.append_events('alpha', 'early', [two, one, three]), mixed)


WORKER = '''
import sys
sys.addaudithook(lambda event, args: (_ for _ in ()).throw(RuntimeError('network denied')) if event.startswith('socket.') else None)
from episodic_memory import Store, EventInput, SequenceConflict
with Store(sys.argv[1]) as store:
    print('ready', flush=True)
    sys.stdin.readline()
    try:
        r = store.append_events('alpha', 'early', [EventInput(sys.argv[2], 'note', 'worker')], expected_last_sequence=0 if sys.argv[3]=='cas' else None)
        print('ok:'+str(r.last_sequence), flush=True)
    except SequenceConflict:
        print('conflict', flush=True)
'''


class A06Transactions(StoreTest):
    def test_expected_sequence_and_no_gaps(self):
        self.store.append_events('alpha', 'early', [EventInput('one', 'note', '')], expected_last_sequence=0)
        with self.assertRaises(SequenceConflict):
            self.store.append_events('alpha', 'early', [EventInput('two', 'note', '')], expected_last_sequence=0)
        second = self.store.append_events('alpha', 'early', [EventInput('two', 'note', '')], expected_last_sequence=1)
        self.assertEqual(second.last_sequence, 2)

    def test_concurrent_independent_processes(self):
        for mode in ('cas', 'append'):
            with self.subTest(mode=mode):
                path = self.path.parent / f'{mode}.db'
                with Store(path) as store:
                    store.create_project('alpha', 'fixture')
                    store.create_episode('alpha', 'early')
                processes = [subprocess.Popen([sys.executable, '-c', WORKER, str(path), f'key{i}', mode],
                                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                              stderr=subprocess.PIPE, text=True) for i in range(2)]
                try:
                    # Bounded readiness via selector avoids a hung test worker.
                    import selectors
                    for process in processes:
                        with selectors.DefaultSelector() as selector:
                            selector.register(process.stdout, selectors.EVENT_READ)
                            self.assertTrue(selector.select(10), 'worker startup timeout')
                        self.assertEqual(process.stdout.readline().strip(), 'ready')
                    for process in processes:
                        process.stdin.write('go\n')
                        process.stdin.flush()
                    results = []
                    for process in processes:
                        stdout, stderr = process.communicate(timeout=10)
                        self.assertEqual(process.returncode, 0, stderr)
                        results.append(stdout.strip())
                    self.assertEqual(sorted(results), ['conflict', 'ok:1'] if mode=='cas' else ['ok:1', 'ok:2'])
                    with Store(path) as store:
                        self.assertEqual([e.sequence for e in store.read_events('alpha', 'early')],
                                         [1] if mode=='cas' else [1, 2])
                finally:
                    for process in processes:
                        if process.poll() is None:
                            process.kill()
                        process.communicate(timeout=10)

    def test_interrupt_during_batch_rolls_back(self):
        with fault_connections(), Store(self.path) as store:
            connection = store._connection
            connection.failure_prefix = 'INSERT INTO events'
            connection.failure_number = 2
            connection.fault = KeyboardInterrupt()
            with self.assertRaises(KeyboardInterrupt):
                store.append_events('alpha', 'early', [EventInput('one', 'note', ''), EventInput('two', 'note', '')])
            self.assertFalse(connection.in_transaction)
            self.assertEqual(store.read_events('alpha', 'early'), ())
            connection.failure_prefix = None
            self.assertEqual(store.append_events('alpha', 'early', [EventInput('one', 'note', '')]).last_sequence, 1)

    def test_process_kill_before_and_after_event_commit(self):
        script = """
import sys, sqlite3
sys.addaudithook(lambda event, args: (_ for _ in ()).throw(RuntimeError('network denied')) if event.startswith('socket.') else None)
from episodic_memory import Store, EventInput
from episodic_memory import _database
original = sqlite3.connect
class BarrierConnection(sqlite3.Connection):
    armed = False
    def execute(self, sql, parameters=()):
        if self.armed and sql == 'COMMIT':
            if sys.argv[2] == 'after':
                super().execute(sql, parameters)
            print('barrier', flush=True)
            sys.stdin.readline()
            raise RuntimeError('parent should kill at barrier')
        return super().execute(sql, parameters)
def connect(*args, **kwargs):
    if args[0] != ':memory:':
        kwargs['factory'] = BarrierConnection
    return original(*args, **kwargs)
_database.sqlite3.connect = connect
with Store(sys.argv[1]) as store:
    store._connection.armed = True
    store.append_events('alpha', 'early', [EventInput('crash-key','note','exact')], expected_last_sequence=0)
"""
        import selectors
        for phase in ('before', 'after'):
            with self.subTest(phase=phase):
                path = self.path.parent / f'crash-{phase}.db'
                with Store(path) as store:
                    store.create_project('alpha', 'fixture')
                    store.create_episode('alpha', 'early')
                process = subprocess.Popen([sys.executable, '-c', script, str(path), phase],
                                           stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                           stderr=subprocess.PIPE, text=True)
                try:
                    with selectors.DefaultSelector() as selector:
                        selector.register(process.stdout, selectors.EVENT_READ)
                        self.assertTrue(selector.select(10), 'commit barrier timeout')
                    self.assertEqual(process.stdout.readline().strip(), 'barrier')
                    process.kill()
                    _, stderr = process.communicate(timeout=10)
                    self.assertLess(process.returncode, 0, stderr)
                    with Store(path) as store:
                        events = store.read_events('alpha', 'early')
                        self.assertEqual(len(events), 0 if phase == 'before' else 1)
                        replay = store.append_events('alpha', 'early', [EventInput('crash-key','note','exact')], expected_last_sequence=0)
                        self.assertEqual(replay.last_sequence, 1)
                        if phase == 'after':
                            self.assertEqual(replay.events, events)
                        self.assertEqual(len(store.read_events('alpha', 'early')), 1)
                        self.assertEqual(store._connection.execute('PRAGMA integrity_check').fetchall(), [('ok',)])
                finally:
                    if process.poll() is None:
                        process.kill()
                    process.communicate(timeout=10)

    def test_event_id_collision_is_failure_not_overwrite(self):
        class FixedUUID:
            hex = 'a'*32
        with patch('episodic_memory.store.uuid4', return_value=FixedUUID()):
            with self.assertRaises(StorageFailure):
                self.store.append_events('alpha', 'early', [EventInput('one', 'note', ''), EventInput('two', 'note', '')])
        self.assertEqual(self.store.read_events('alpha', 'early'), ())


class A07Failures(StoreTest):
    def test_connection_settings_and_busy_lock(self):
        for timeout in (0, 25, 3000):
            from episodic_memory import Config
            with Store(self.path, config=Config(busy_timeout_ms=timeout)) as store:
                c = store._connection
                for pragma, expected in (('foreign_keys', 1), ('journal_mode', 'wal'), ('synchronous', 2), ('busy_timeout', timeout)):
                    self.assertEqual(c.execute(f'PRAGMA {pragma}').fetchone(), (expected,))
                if timeout == 3000:
                    continue
                episode = f'lock-{timeout}'
                store.create_episode('alpha', episode)
                holder = CONNECT(self.path, isolation_level=None)
                try:
                    holder.execute('BEGIN IMMEDIATE')
                    with self.assertRaises(StorageBusy):
                        store.append_events('alpha', episode, [EventInput('key', 'note', '')])
                    with self.assertRaises(StorageBusy):
                        Store(self.path, config=Config(busy_timeout_ms=timeout))
                finally:
                    holder.execute('ROLLBACK')
                    holder.close()
                self.assertEqual(store.read_events('alpha', episode), ())
                self.assertEqual(store.append_events('alpha', episode, [EventInput('key', 'note', '')]).last_sequence, 1)

    def test_injected_full_io_commit_errors_leave_no_partial_batch(self):
        for prefix, number, code in (('INSERT INTO events', 2, sqlite3.SQLITE_FULL),
                                     ('INSERT INTO events', 2, sqlite3.SQLITE_IOERR),
                                     ('COMMIT', 1, sqlite3.SQLITE_IOERR)):
            with self.subTest(prefix=prefix, code=code):
                with fault_connections(), Store(self.path) as store:
                    c = store._connection
                    c.failure_prefix, c.failure_number = prefix, number
                    c.seen, c.fault = 0, sqlite_fault(code)
                    with self.assertRaises(StorageFailure):
                        store.append_events('alpha', 'early', [EventInput('one', 'note', ''), EventInput('two', 'note', '')])
                    self.assertFalse(c.in_transaction)
                    c.failure_prefix = None
                    self.assertEqual(store.read_events('alpha', 'early'), ())
                self.assertEqual(self.sql('PRAGMA integrity_check'), [('ok',)])

    def test_real_sqlite_full_via_page_limit(self):
        c = self.store._connection
        pages = c.execute('PRAGMA page_count').fetchone()[0]
        c.execute(f'PRAGMA max_page_count={pages}')
        with self.assertRaises(StorageFailure):
            self.store.append_events('alpha', 'early', [EventInput('large', 'note', 'x'*65536)])
        self.assertEqual(self.store.read_events('alpha', 'early'), ())
        self.assertEqual(c.execute('PRAGMA integrity_check').fetchall(), [('ok',)])

    def test_rollback_failure_closes_connection(self):
        with fault_connections(), Store(self.path) as store:
            c = store._connection
            c.failure_prefix, c.fault = 'INSERT INTO events', sqlite_fault(sqlite3.SQLITE_IOERR)
            c.fail_rollback = True
            with self.assertRaisesRegex(StorageFailure, 'rollback failed'):
                store.append_events('alpha', 'early', [EventInput('one', 'note', '')])
            with self.assertRaises(StorageFailure):
                store.read_events('alpha', 'early')
        self.assertEqual(self.store.read_events('alpha', 'early'), ())

    def test_corrupt_file_is_not_repaired(self):
        path = self.path.parent / 'corrupt.db'
        content = b'not a sqlite database' * 100
        path.write_bytes(content)
        with self.assertRaises(StorageCorrupt):
            Store(path)
        self.assertEqual(path.read_bytes(), content)

    def test_hash_mismatch_and_foreign_key_corruption(self):
        self.store.append_events('alpha', 'early', [EventInput('one', 'note', 'original')])
        self.sql("UPDATE events SET payload='changed'")  # Out-of-band corruption simulation.
        with self.assertRaises(StorageCorrupt):
            self.store.read_events('alpha', 'early')
        with self.assertRaises(StorageCorrupt):
            self.store.append_events('alpha', 'early', [EventInput('one', 'note', 'original')])
        self.sql("UPDATE events SET episode_id='missing'")
        with self.assertRaises(StorageCorrupt):
            Store(self.path)

    def test_local_path_restrictions(self):
        for value in (':memory:', '', '.', 'file:test.db', 'https://invalid/db', '//host/share.db',
                      self.path.parent, self.path.parent / 'missing' / 'db', 17):
            with self.subTest(value=str(value)):
                with self.assertRaises(InvalidInput):
                    Store(value)
        link = self.path.parent / 'link.db'
        link.symlink_to(self.path)
        with self.assertRaises(InvalidInput):
            Store(link)
        sidecar = self.path.parent / 'side.db-wal'
        sidecar.symlink_to(self.path)
        with self.assertRaises(InvalidInput):
            Store(self.path.parent / 'side.db')
