"""Synchronized subprocess probes. Never imported by the runtime."""

import json
import sqlite3
import sys


def deny(event, args):
    if event.startswith('socket.'):
        raise RuntimeError('network denied in checkpoint worker')


sys.addaudithook(deny)

from episodic_memory import (
    CheckpointStore, ContextAssembler, EventInput, GenerationConflict, IdempotencyConflict,
    IneligibleRecord, InvalidInput, ProjectMismatch, RecordInput, RequiredContextOverflow,
    SourceRef, StaleCheckpoint,
)


def write(store, checkpoint_id, value='new'):
    return store.checkpoint('alpha', 'early', checkpoint_id, expected_generation=1, expected_last_sequence=1,
                            record_ids=['one'], pending_steps=[], caller_state={'value': value},
                            repository_fingerprint='rev1')


def crash(path, stage):
    from episodic_memory import _database
    original = sqlite3.connect

    def barrier():
        print('barrier', flush=True)
        sys.stdin.readline()
        raise RuntimeError('parent must kill worker at barrier')

    class BarrierConnection(sqlite3.Connection):
        armed = False

        def execute(self, sql, parameters=()):
            if self.armed and ((stage == 'before_begin' and sql == 'BEGIN IMMEDIATE')
                               or (stage == 'pre_commit' and sql == 'COMMIT')):
                barrier()
            result = super().execute(sql, parameters)
            if self.armed and ((stage == 'after_header' and sql.startswith('INSERT INTO checkpoints'))
                               or (stage == 'after_reference' and sql.startswith('INSERT INTO checkpoint_records'))
                               or (stage == 'post_commit' and sql == 'COMMIT')):
                barrier()
            return result

    def connect(*args, **kwargs):
        if args[0] != ':memory:':
            kwargs['factory'] = BarrierConnection
        return original(*args, **kwargs)

    _database.sqlite3.connect = connect
    with CheckpointStore(path) as store:
        store._connection.armed = True
        write(store, 'cp2')


def competing(path, checkpoint_id, value):
    with CheckpointStore(path) as store:
        print('ready', flush=True)
        sys.stdin.readline()
        try:
            result = write(store, checkpoint_id, value)
            print('ok:' + str(result.generation), flush=True)
        except GenerationConflict:
            print('generation-conflict', flush=True)
        except IdempotencyConflict:
            print('idempotency-conflict', flush=True)


def scenario_create(path):
    with CheckpointStore(path) as store:
        for project in ('alpha', 'beta'):
            store.create_project(project, 'synthetic:' + project)
            store.create_episode(project, 'early')
        store.create_episode('alpha', 'later')
        e1_input = EventInput('constraint-1', 'instruction', 'Do not send telemetry. Keep timeout at 250 ms.',
                              observed_at='2020-01-01T00:00:00.000000Z')
        e1, e2 = store.append_events('alpha', 'early', [e1_input, EventInput(
            'retry', 'observation', 'Retry limit is 3.', observed_at='2020-01-01T00:00:01.000000Z')]).events
        assert (e1.sequence, e2.sequence) == (1, 2)
        store.put_records('alpha', [RecordInput('constraint', 'constraint', e1.payload, (SourceRef(e1.event_id),), polarity='negated'),
                                    RecordInput('retry-old', 'fact', e2.payload, (SourceRef(e2.event_id),))])
        gap = store.append_events('alpha', 'early', [EventInput(f'gap-{i:02}', 'note', f'Intervening event {i:02}.',
                                  observed_at='2020-01-01T00:00:02.000000Z') for i in range(1, 11)]).events
        assert [event.sequence for event in gap] == list(range(3, 13))
        assert store.append_events('alpha', 'early', [e1_input]).events == (e1,)
        assert len(store.read_events('alpha', 'early')) == 12
        e3 = store.append_events('alpha', 'later', [EventInput('retry-revision', 'observation', 'Retry limit is 5.',
                                  observed_at='2020-01-01T00:00:03.000000Z')]).events[0]
        store.put_records('alpha', [RecordInput('retry-new', 'fact', e3.payload, (SourceRef(e3.event_id),), supersedes='retry-old')])
        beta = store.append_events('beta', 'early', [EventInput('beta', 'instruction', 'Do not send telemetry. Keep timeout at 999 ms.')]).events[0]
        store.put_records('beta', [RecordInput(name, 'constraint', beta.payload, (SourceRef(beta.event_id),))
                                   for name in ('constraint', 'beta-only')])
        cp = store.checkpoint('alpha', 'later', 'cp-1', expected_generation=0, expected_last_sequence=1,
                              record_ids=['constraint', 'retry-new'], pending_steps=['verify timeout'],
                              caller_state={'next': 'apply'}, repository_fingerprint='rev-1')
        assert cp.generation == 1
        e4 = store.append_events('alpha', 'later', [EventInput('after', 'note', 'After checkpoint.')]).events[0]
        assert e4.sequence == 2
    print('scenario commits acknowledged; network attempts=0')


def scenario_resume(path):
    with CheckpointStore(path) as store:
        result = store.resume('alpha', 'later', 'rev-1')
        cp = result.checkpoint
        assert cp.generation == 1 and cp.last_sequence == 1
        assert cp.pending_steps == ('verify timeout',) and cp.caller_state == {'next': 'apply'}
        assert [(e.sequence, e.payload) for e in result.events] == [(2, 'After checkpoint.')]
        assert result.next_cursor is None
        e1 = store.read_events('alpha', 'early', limit=1)[0]
        matches = store.retrieve('alpha', 'telemetry')
        assert len(matches) == 1 and matches[0].record.record_id == 'constraint'
        assert matches[0].record.text == 'Do not send telemetry. Keep timeout at 250 ms.'
        assert matches[0].record.sources == (SourceRef(e1.event_id),)
        retry = store.retrieve('alpha', 'Retry limit')
        assert [(m.record.record_id, m.record.text) for m in retry] == [('retry-new', 'Retry limit is 5.')]
        assert store.get_record('alpha', 'retry-old').state == 'superseded'
        beta = store.retrieve('beta', 'telemetry')
        assert {m.record.record_id for m in beta} == {'constraint', 'beta-only'}
        assert all(m.record.text == 'Do not send telemetry. Keep timeout at 999 ms.' for m in beta)
        assembler = ContextAssembler(store)
        options = dict(mandatory_ids=['constraint', 'retry-new'])
        bundle = assembler.assemble_context('alpha', '', **options)
        assert bundle.record_ids == ('constraint', 'retry-new')
        document = json.loads(bundle.payload)
        assert [r['text'] for r in document['records']] == [e1.payload, 'Retry limit is 5.']
        assert document['records'][0]['sources'][0]['event_id'] == e1.event_id
        e3 = store.read_events('alpha', 'later', limit=1)[0]
        assert document['records'][1]['sources'][0]['event_id'] == e3.event_id
        assert assembler.assemble_context('alpha', '', **options).payload == bundle.payload
        assert assembler.assemble_context('alpha', '', byte_budget=len(bundle.payload), **options).payload == bundle.payload
        try:
            assembler.assemble_context('alpha', '', byte_budget=len(bundle.payload)-1, **options)
        except RequiredContextOverflow as error:
            assert (error.required_bytes, error.provided_bytes) == (len(bundle.payload), len(bundle.payload)-1)
            assert not hasattr(error, 'payload') and not hasattr(error, 'bundle')
        else:
            raise AssertionError('required overflow absent')
        failures = [
            (InvalidInput, lambda: assembler.assemble_context('alpha', '', byte_budget=0, **options)),
            (StaleCheckpoint, lambda: store.resume('alpha', 'later', 'rev-2')),
            (IneligibleRecord, lambda: assembler.assemble_context('alpha', '', mandatory_ids=['retry-old'])),
            (ProjectMismatch, lambda: store.get_record('alpha', 'beta-only')),
            (ProjectMismatch, lambda: store.put_records('alpha', [RecordInput('bad', 'fact', '', beta[0].record.sources)])),
        ]
        for expected, operation in failures:
            try:
                operation()
            except expected:
                pass
            else:
                raise AssertionError('required failure absent')
        store.check_integrity()
    print('D04 exact scenario passed; network attempts=0')


if __name__ == '__main__':
    mode, path = sys.argv[1:3]
    if mode == 'crash':
        crash(path, sys.argv[3])
    elif mode == 'competing':
        competing(path, sys.argv[3], sys.argv[4])
    elif mode == 'scenario-create':
        scenario_create(path)
    elif mode == 'scenario-resume':
        scenario_resume(path)
    else:
        raise RuntimeError('unknown test worker mode')
