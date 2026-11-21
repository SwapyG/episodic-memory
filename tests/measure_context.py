"""Offline warm assembly timings; synthetic fixtures, no task-success claims."""

import json
import math
import os
from pathlib import Path
import platform
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time


attempts = []


def deny_network(event, args):
    if event.startswith('socket.'):
        attempts.append(event)
        raise RuntimeError('network disabled during local measurement')


sys.addaudithook(deny_network)

from episodic_memory import ContextAssembler, EventInput, RecordInput, RecordStore, SourceRef


def measure(count, repetitions):
    with tempfile.TemporaryDirectory(prefix='.p1c-measure-', dir=Path.cwd()) as directory:
        with RecordStore(Path(directory) / 'measure.db') as store:
            store.create_project('synthetic', 'synthetic:measurement')
            store.create_episode('synthetic', 'one')
            event = store.append_events('synthetic', 'one', [EventInput('source', 'note', 'synthetic source')]).events[0]
            for offset in range(0, count, 100):
                store.put_records('synthetic', [RecordInput(
                    f'r{i:06}', 'constraint',
                    f'Do NOT send telemetry. Limit 250 ms. module{i % 100}. ' + 'é😀 detail ' * repetitions,
                    (SourceRef(event.event_id),), polarity='negated')
                    for i in range(offset, min(offset + 100, count))])
            assembler = ContextAssembler(store)
            rows = []
            for query in ('telemetry', 'module42'):
                for budget in (8192, 32768, 131072):
                    options = dict(mandatory_ids=['r000000', 'r000001'], byte_budget=budget)
                    expected = assembler.assemble_context('synthetic', query, **options)
                    samples = []
                    for _ in range(30):
                        start = time.perf_counter_ns()
                        result = assembler.assemble_context('synthetic', query, **options)
                        samples.append((time.perf_counter_ns() - start) / 1e6)
                        assert result == expected
                        assert result.serialized_bytes == len(result.payload) <= budget
                        assert result.record_ids[:2] == ('r000000', 'r000001')
                    rows.append(dict(records=count, text_repetitions=repetitions, query=query,
                                     budget=budget, bytes=expected.serialized_bytes,
                                     included=len(expected.record_ids), omitted=len(expected.omissions),
                                     samples=len(samples), median_ms=round(statistics.median(samples), 3),
                                     p95_ms=round(sorted(samples)[math.ceil(.95 * len(samples)) - 1], 3)))
            return rows


def main():
    hardware = {'architecture': platform.machine(), 'logical_cpus': os.cpu_count()}
    if platform.system() == 'Darwin':
        for key in ('machdep.cpu.brand_string', 'hw.memsize'):
            result = subprocess.run(['sysctl', '-n', key], capture_output=True, text=True)
            hardware[key] = result.stdout.strip() if result.returncode == 0 else 'unavailable'
    report = {'python': platform.python_version(), 'sqlite': sqlite3.sqlite_version,
              'platform': platform.platform(), 'hardware': hardware, 'measurements': []}
    for count, repetitions in ((100, 1), (1000, 1), (5000, 1), (1000, 100)):
        report['measurements'].extend(measure(count, repetitions))
    report['network_attempts'] = len(attempts)
    assert not attempts
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
