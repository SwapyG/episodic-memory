from pathlib import Path
import selectors
import subprocess
import sys

from episodic_memory import CheckpointStore, IdempotencyConflict
from checkpoint_support import CheckpointTest
from support import CONNECT

WORKER = str(Path(__file__).with_name('checkpoint_worker.py'))


class D03Processes(CheckpointTest):
    def copy(self, name):
        path = self.path.parent / name
        target = CONNECT(path)
        try:
            self.store._connection.backup(target)
        finally:
            target.close()
        return path

    def ready(self, process, expected):
        with selectors.DefaultSelector() as selector:
            selector.register(process.stdout, selectors.EVENT_READ)
            self.assertTrue(selector.select(10), 'worker barrier timeout')
        self.assertEqual(process.stdout.readline().strip(), expected)

    def stop(self, process):
        if process.poll() is None:
            process.kill()
        process.communicate(timeout=10)

    def test_real_process_kills_at_five_transaction_boundaries_and_retry(self):
        original = self.checkpoint()
        for stage in ('before_begin', 'after_header', 'after_reference', 'pre_commit', 'post_commit'):
            with self.subTest(stage=stage):
                path = self.copy(stage + '.db')
                process = subprocess.Popen([sys.executable, WORKER, 'crash', str(path), stage],
                                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
                try:
                    self.ready(process, 'barrier')
                    process.kill()
                    _, stderr = process.communicate(timeout=10)
                    self.assertLess(process.returncode, 0, stderr)
                    with CheckpointStore(path) as store:
                        cp = store.resume('alpha', 'early', 'rev1').checkpoint
                        self.assertEqual(cp.generation, 2 if stage == 'post_commit' else 1)
                        if stage != 'post_commit':
                            self.assertEqual(cp, original)
                        else:
                            self.assertEqual(cp.caller_state, {'value': 'new'})
                        args = dict(expected_generation=1, expected_last_sequence=1, record_ids=['one'],
                                    pending_steps=[], caller_state={'value': 'new'}, repository_fingerprint='rev1')
                        retry = store.checkpoint('alpha', 'early', 'cp2', **args)
                        self.assertEqual(retry.generation, 2)
                        self.assertEqual(store.checkpoint('alpha', 'early', 'cp2', **args), retry)
                        with self.assertRaises(IdempotencyConflict):
                            store.checkpoint('alpha', 'early', 'cp2', **(args | {'caller_state': {'value': 'changed'}}))
                        self.assertEqual(store._connection.execute('SELECT COUNT(*) FROM checkpoints').fetchone(), (2,))
                        self.assertEqual(store._connection.execute('SELECT COUNT(*) FROM checkpoint_records').fetchone(), (2,))
                        store.check_integrity()
                finally:
                    self.stop(process)

    def test_competing_process_generations_and_identical_or_conflicting_ids(self):
        self.checkpoint()
        for mode in ('distinct', 'identical', 'conflicting'):
            with self.subTest(mode=mode):
                path = self.copy(mode + '.db')
                processes = [subprocess.Popen([sys.executable, WORKER, 'competing', str(path),
                                               f'cp{i}' if mode == 'distinct' else 'same',
                                               str(i) if mode == 'conflicting' else 'same-state'],
                                              stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                              stderr=subprocess.PIPE, text=True) for i in (2, 3)]
                try:
                    for process in processes:
                        self.ready(process, 'ready')
                    for process in processes:
                        process.stdin.write('go\n'); process.stdin.flush()
                    results = []
                    for process in processes:
                        stdout, stderr = process.communicate(timeout=10)
                        self.assertEqual(process.returncode, 0, stderr)
                        results.append(stdout.strip())
                    expected = {'distinct': ['generation-conflict', 'ok:2'],
                                'identical': ['ok:2', 'ok:2'], 'conflicting': ['idempotency-conflict', 'ok:2']}[mode]
                    self.assertEqual(sorted(results), expected)
                    with CheckpointStore(path) as store:
                        self.assertEqual(store.resume('alpha', 'early', 'rev1').checkpoint.generation, 2)
                        self.assertEqual(store._connection.execute('SELECT COUNT(*) FROM checkpoints').fetchone(), (2,))
                finally:
                    for process in processes:
                        self.stop(process)


class D04Scenario(CheckpointTest):
    def test_documented_scenario_in_two_fresh_network_denied_processes(self):
        path = self.path.parent / 'scenario.db'
        for mode, expected in [('scenario-create', 'scenario commits acknowledged; network attempts=0'),
                               ('scenario-resume', 'D04 exact scenario passed; network attempts=0')]:
            result = subprocess.run([sys.executable, WORKER, mode, str(path)], capture_output=True, text=True, timeout=15)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout.strip(), expected)
