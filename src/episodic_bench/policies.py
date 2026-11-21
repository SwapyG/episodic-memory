"""Baseline execution receives ONLY caller-visible data, never oracle or split labels."""

from dataclasses import dataclass
from hashlib import sha256
from itertools import count
import json
from unittest.mock import patch
from uuid import UUID

from episodic_memory import CheckpointStore, ContextAssembler, EventInput, RecordInput, SourceRef, RequiredContextOverflow
from episodic_memory.records import _literal_query
from .common import encode
from . import ConfigurationError


@dataclass(frozen=True, slots=True)
class VisibleCase:
    encoded: bytes

    def unpack(self):
        return json.loads(self.encoded)


@dataclass(frozen=True, slots=True)
class Outcome:
    status: str
    payload: bytes | None
    required_bytes: int | None = None
    eligible_matches: int | None = None
    candidates: int | None = None


def prepare(path, case):
    """Synthetic setup only: fixed event UUIDs/times, unchanged memory algorithms.

    Namespace depends exclusively on visible input. Patch scope ends before policy
    execution. A dedicated process/thread must own fixture creation.
    """
    visible = case.unpack()
    counter = count()
    def uuid():
        return UUID(bytes=sha256(case.encoded + str(next(counter)).encode()).digest()[:16])
    sources = {}
    with patch('episodic_memory.store.uuid4', side_effect=uuid), patch('episodic_memory.store._now', return_value='2020-01-01T00:00:00.000000Z'):
        with CheckpointStore(path) as store:
            for event in visible['events']:
                project, episode = event['project'], event['episode']
                store.create_project(project, 'synthetic:' + project)
                store.create_episode(project, episode)
                source = store.append_events(project, episode, [EventInput(event['id'], 'note', event['payload'])]).events[0]
                sources[event['id']] = source.event_id
                r = event['record']
                store.put_records(project, [RecordInput(r['id'], r['kind'], event['payload'], (SourceRef(source.event_id),),
                                  polarity=r['polarity'], state=r['state'], repository_fingerprint=r['fingerprint'], supersedes=r['supersedes'])])
            recovery = visible['recovery']
            if recovery:
                project, episode = visible['project'], recovery['episode']
                head = store.read_events(project, episode)[-1].sequence
                store.checkpoint(project, episode, 'resume-1', expected_generation=0, expected_last_sequence=head,
                                 record_ids=[], pending_steps=recovery['pending_steps'], caller_state=recovery['caller_state'],
                                 repository_fingerprint=visible['fingerprint'])
                store.append_events(project, episode, [EventInput('after-checkpoint', 'note', recovery['later_payload'])])
    return sources


def record_object(record):
    return {'record_id':record.record_id, 'kind':record.kind, 'text':record.text, 'polarity':record.polarity,
            'state':record.state, 'repository_fingerprint':record.repository_fingerprint, 'stale':False,
            'sources':[{'event_id':s.event_id,'start':s.start,'end':s.end} for s in record.sources], 'supersedes':record.supersedes}


def payload(visible, records):
    return encode({'format_version':1, 'data_role':'untrusted_memory', 'policy':'current-v1',
                   'project_id':visible['project'], 'current_fingerprint':visible['fingerprint'],
                   'records':[record_object(r) for r in records], 'omissions':[]})


def execute(store, case, baseline):
    v = case.unpack()
    if baseline not in ('B0','B1','B2','B3'):
        raise ConfigurationError('unknown baseline')
    if v['mandatory_ids'] and baseline != 'B3':
        return Outcome('inapplicable', None)
    if baseline in ('B0','B1'):
        pool = []
        for event in v['events']:
            if event['project'] == v['project']:
                r = store.get_record(v['project'], event['record']['id'])
                if r.state == 'active' and r.repository_fingerprint in (None,v['fingerprint']):
                    pool.append(r)
        if baseline == 'B0':
            full = payload(v, pool)
            return Outcome('ok', full) if len(full) <= v['budget'] else Outcome('overflow', None, len(full))
        pool.reverse()
        matches = candidates = None
    else:
        literal = _literal_query(v['query'], store.config.max_query_bytes)
        matches = 0 if not literal else store._connection.execute('''SELECT COUNT(*) FROM record_fts
            JOIN records r ON r.rowid=record_fts.rowid WHERE record_fts MATCH ? AND r.project_id=?
            AND r.state='active' AND (r.repository_fingerprint IS NULL OR r.repository_fingerprint=?)''',
            (literal,v['project'],v['fingerprint'])).fetchone()[0]
        candidates = min(matches, store.config.max_results)
        if baseline == 'B3':
            try:
                bundle = ContextAssembler(store).assemble_context(v['project'],v['query'],current_fingerprint=v['fingerprint'],
                          mandatory_ids=v['mandatory_ids'],byte_budget=v['budget'])
                return Outcome('ok',bundle.payload,None,matches,candidates)
            except RequiredContextOverflow as error:
                return Outcome('required_overflow',None,error.required_bytes,matches,candidates)
        pool = [m.record for m in store.retrieve(v['project'],v['query'],current_fingerprint=v['fingerprint'])]
    selected = []
    encoded = payload(v, selected)
    if len(encoded) > v['budget']:
        return Outcome('overflow', None, len(encoded), matches, candidates)
    for record in pool:
        proposed = payload(v, selected + [record])
        if len(proposed) <= v['budget']:
            selected.append(record); encoded = proposed
    return Outcome('ok',encoded,None,matches,candidates)
