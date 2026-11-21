"""Bounded offline P1B measurement, not a production-scale benchmark.

Three independent synthetic databases per size/condition; no persistent artifacts.
The control drops only the insertion indexing trigger after initialization, solely
in a disposable experimental DB. It is deliberately not a supported Store mode.
"""

import json
import math
from pathlib import Path
import platform
import sqlite3
import statistics
import sys
import tempfile
import time


def deny_network(event, args):
    if event.startswith('socket.'):
        raise RuntimeError('network disabled during local measurement')


sys.addaudithook(deny_network)

from episodic_memory import EventInput, RecordInput, RecordStore, SourceRef


def measure(count, indexed):
    with tempfile.TemporaryDirectory(prefix='.p1b-measure-', dir=Path.cwd()) as directory:
        path = Path(directory) / 'measurement.db'
        with RecordStore(path) as store:
            store.create_project('synthetic', 'synthetic:measurement')
            store.create_episode('synthetic', 'one')
            event = store.append_events('synthetic', 'one', [EventInput('source', 'note', 'synthetic controlled source')]).events[0]
            if not indexed:
                store._connection.execute('DROP TRIGGER records_insert')
            store._connection.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            initial_bytes = path.stat().st_size
            items = [RecordInput(f'r{i:06}', 'constraint',
                                 f'Do not send telemetry. Retry limit {i % 7}. module{i % 100}',
                                 (SourceRef(event.event_id),), polarity='negated') for i in range(count)]
            start = time.perf_counter_ns()
            for offset in range(0, count, 100):
                store.put_records('synthetic', items[offset:offset+100])
            ingest_ms = (time.perf_counter_ns() - start) / 1e6
            actual = store._connection.execute('SELECT COUNT(*) FROM records').fetchone()[0]
            matches = store._connection.execute('SELECT COUNT(*) FROM record_fts WHERE record_fts MATCH ?', ('"telemetry"',)).fetchone()[0]
            assert actual == count and matches == (count if indexed else 0)
            wal_bytes = Path(str(path)+'-wal').stat().st_size
            store._connection.execute('PRAGMA wal_checkpoint(TRUNCATE)')
            growth = path.stat().st_size - initial_bytes
            latencies = {}
            if indexed:
                store.check_integrity()
                for query in ('telemetry', 'module42'):
                    available = count if query == 'telemetry' else sum(i % 100 == 42 for i in range(count))
                    for limit in (1, 50):
                        store.retrieve('synthetic', query, limit=limit)  # Warm-up excluded.
                        samples = []
                        for _ in range(20):
                            start = time.perf_counter_ns()
                            result = store.retrieve('synthetic', query, limit=limit)
                            samples.append((time.perf_counter_ns() - start) / 1e6)
                            assert len(result) == min(limit, available)
                        latencies[f'{query}/limit{limit}'] = samples
            return dict(indexed_records=matches, ingest_ms=ingest_ms,
                        database_growth_bytes=growth, wal_snapshot_bytes=wal_bytes,
                        latency_ms=latencies)


def main():
    report = {'environment': {'python':platform.python_version(), 'sqlite':sqlite3.sqlite_version,
                             'system':platform.system(), 'release':platform.release(), 'machine':platform.machine()},
              'trials_per_condition':3, 'warm_samples_per_query_per_trial':20, 'measurements':[]}
    for count in (100, 1000, 5000):
        trials = {False:[], True:[]}
        for trial in range(3):
            # Counterbalance order; no formal statistical claim from three trials.
            for indexed in ((False, True) if trial % 2 == 0 else (True, False)):
                trials[indexed].append(measure(count, indexed))
        indexed, control = trials[True], trials[False]
        summary = {'records':count, 'indexed_records':indexed[0]['indexed_records'],
                   'indexed_ingest_ms':[round(r['ingest_ms'],3) for r in indexed],
                   'control_ingest_ms':[round(r['ingest_ms'],3) for r in control],
                   'indexed_growth_bytes':[r['database_growth_bytes'] for r in indexed],
                   'control_growth_bytes':[r['database_growth_bytes'] for r in control],
                   'indexed_wal_snapshot_bytes':[r['wal_snapshot_bytes'] for r in indexed],
                   'latency_ms':{}}
        for query in indexed[0]['latency_ms']:
            samples = sorted(sample for r in indexed for sample in r['latency_ms'][query])
            summary['latency_ms'][query] = {'samples':len(samples), 'median':round(statistics.median(samples),3),
                                            'p95':round(samples[math.ceil(.95 * len(samples))-1],3)}
        report['measurements'].append(summary)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
