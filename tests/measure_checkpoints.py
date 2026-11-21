"""Bounded local engineering measurements; no agent workload or research benchmark."""

import json
import math
import os
from pathlib import Path
import platform
import sqlite3
import statistics
import sys
import tempfile
import time

attempts = []


def deny(event, args):
    if event.startswith('socket.'):
        attempts.append(event)
        raise RuntimeError('network denied')


sys.addaudithook(deny)

from episodic_memory import CheckpointStore, EventInput, RecordInput, SourceRef


def summary(samples):
    return {'samples': len(samples), 'median_ms': round(statistics.median(samples), 3),
            'p95_ms': round(sorted(samples)[math.ceil(.95 * len(samples)) - 1], 3)}


def measure(size, references, later_count):
    with tempfile.TemporaryDirectory(prefix='.p1d-measure-', dir=Path.cwd()) as directory:
        path = Path(directory) / 'measurement.db'
        with CheckpointStore(path) as store:
            store.create_project('synthetic', 'synthetic:measurement')
            store.create_episode('synthetic', 'one')
            event = store.append_events('synthetic', 'one', [EventInput('source', 'note', 'Do not exceed 250 ms.')]).events[0]
            ids = [f'r{i:02}' for i in range(references)]
            if ids:
                store.put_records('synthetic', [RecordInput(name, 'constraint', event.payload, (SourceRef(event.event_id),)) for name in ids])
            base = len(json.dumps({'pending_steps': [], 'caller_state': {'value': ''}},
                                 sort_keys=True, separators=(',', ':')).encode())
            available = size - base
            state = {'value': 'é' * (available // 2) + 'x' * (available % 2)}
            def checkpoint(i):
                return store.checkpoint('synthetic', 'one', f'cp{i:03}', expected_generation=i, expected_last_sequence=1,
                                         record_ids=ids, pending_steps=[], caller_state=state, repository_fingerprint='rev1')
            checkpoint(0)  # Warm-up excluded.
            store._connection.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            initial_size = path.stat().st_size
            checkpoints = []
            for i in range(1, 31):
                start = time.perf_counter_ns()
                cp = checkpoint(i)
                checkpoints.append((time.perf_counter_ns()-start)/1e6)
                assert cp.generation == i+1 and len(cp.state_json.encode()) == size
            wal_size = Path(str(path)+'-wal').stat().st_size
            store._connection.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            database_growth = path.stat().st_size - initial_size
            if later_count:
                store.append_events('synthetic', 'one', [EventInput(f'later{i}', 'note', f'Later event {i} 😀') for i in range(later_count)])
            expected = store.resume('synthetic', 'one', 'rev1')  # Warm-up excluded.
            resumes = []
            for _ in range(30):
                start = time.perf_counter_ns()
                result = store.resume('synthetic', 'one', 'rev1')
                resumes.append((time.perf_counter_ns()-start)/1e6)
                assert result == expected and result.next_cursor is None
                assert len(result.events) == later_count
            return dict(state_bytes=size, references=references, replay_events=later_count,
                        checkpoint_envelope_bytes=len(cp.payload), checkpoint=summary(checkpoints),
                        resume=summary(resumes), growth_for_30_generations_bytes=database_growth,
                        wal_snapshot_bytes=wal_size)


def main():
    report = {'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version,
              'platform': platform.platform(), 'architecture': platform.machine(),
              'logical_cpus': os.cpu_count(), 'measurements': []}
    for condition in ((1024, 0, 0), (1024, 1, 100), (32768, 50, 0), (65536, 50, 100)):
        report['measurements'].append(measure(*condition))
    assert not attempts
    report['network_attempts'] = len(attempts)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
