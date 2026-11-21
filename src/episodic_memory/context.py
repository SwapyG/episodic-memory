"""Exact-byte current-context assembly. No summaries, inference, or checkpoints."""

from dataclasses import dataclass
import json
from typing import Literal

from . import _database as db
from .errors import BudgetExceeded, IneligibleRecord, InvalidInput, RequiredContextOverflow
from .record_types import Record
from .records import RecordStore, _literal_query
from .types import identifier, text


@dataclass(frozen=True, slots=True)
class Omission:
    record_id: str
    reason: Literal['byte_budget'] = 'byte_budget'


@dataclass(frozen=True, slots=True)
class ContextBundle:
    """Immutable output; payload is the entire UTF-8 context, not a prompt role.

    Counts describe only the capped retrieval, never corpus-wide recall. No token
    estimate is implied. All nested values are immutable.
    """

    payload: bytes
    record_ids: tuple[str, ...]
    omissions: tuple[Omission, ...]
    retrieved_count: int
    candidate_limit: int

    @property
    def serialized_bytes(self) -> int:
        return len(self.payload)


def _record_object(record: Record) -> dict:
    return {
        'record_id': record.record_id, 'kind': record.kind, 'text': record.text,
        'polarity': record.polarity, 'state': record.state,
        'repository_fingerprint': record.repository_fingerprint, 'stale': False,
        'sources': [{'event_id': source.event_id, 'start': source.start, 'end': source.end}
                    for source in record.sources],
        'supersedes': record.supersedes,
    }


class ContextAssembler:
    """Compose a thread-confined RecordStore; caller owns its lifetime.

    Only policy 'current-v1' is supported: active, durable/current revision,
    mandatory IDs first (BINARY), then the existing literal-FTS/BM25/ID order.
    To represent a required conflict, pin every required side in mandatory_ids.
    No semantic relationship is inferred from optional text.
    """

    def __init__(self, store: RecordStore) -> None:
        if not isinstance(store, RecordStore):
            raise InvalidInput('RecordStore required')
        self._store = store

    def assemble_context(self, project_id: str, query: str, *,
                         current_fingerprint: str | None = None,
                         mandatory_ids: tuple[str, ...] | list[str] = (),
                         byte_budget: int = 32768,
                         policy: str = 'current-v1') -> ContextBundle:
        """Return the whole bundle or raise a typed payload-free failure.

        Budget is a positive Python integer (not bool); 32768 is a default,
        not a ceiling. Input has at most 100 references / 50 distinct IDs.
        Retrieval considers at most the store's cap, including mandatory hits;
        it never backfills past that cap. Optional omissions consume bytes too.
        """
        store = self._store
        store._check_open()
        identifier(project_id)
        literal = _literal_query(query, store.config.max_query_bytes)
        if type(byte_budget) is not int or byte_budget <= 0:
            raise InvalidInput('byte budget must be a positive integer')
        if policy != 'current-v1' or not isinstance(policy, str):
            raise InvalidInput('unsupported assembly policy')
        if current_fingerprint is not None:
            text(current_fingerprint, 256, nonempty=True)
        if not isinstance(mandatory_ids, (list, tuple)):
            raise InvalidInput('mandatory IDs must be a list or tuple')
        mandatory_ids = tuple(mandatory_ids)
        if len(mandatory_ids) > 100:
            raise BudgetExceeded('mandatory reference count exceeds limit')
        for record_id in mandatory_ids:
            identifier(record_id)
        ids = tuple(sorted(set(mandatory_ids)))
        if len(ids) > 50:
            raise BudgetExceeded('distinct mandatory record count exceeds limit')
        with db.sqlite_errors(), db.transaction(store._connection, write=False):
            store._project(project_id)  # First read establishes the WAL snapshot.
            required = []
            for record_id in ids:
                record = store._load_record(store._record_row(project_id, record_id))
                if record.state != 'active':
                    raise IneligibleRecord(record_id, record.state)
                if (record.repository_fingerprint is not None
                        and record.repository_fingerprint != current_fingerprint):
                    raise IneligibleRecord(record_id, 'stale')
                required.append(record)
            matches = store._retrieve_snapshot(project_id, literal, current_fingerprint,
                                               store.config.max_results)
        # Hydration is complete within the snapshot; immutable records can now
        # be packed without holding a reader open during repeated serialization.
        selected = [_record_object(record) for record in required]
        pinned = set(ids)
        optional = [match.record for match in matches if match.record.record_id not in pinned]
        omitted = {record.record_id for record in optional}

        def serialize(records: list[dict], omissions: set[str]) -> bytes:
            return json.dumps({
                'format_version': 1, 'data_role': 'untrusted_memory',
                'policy': policy, 'project_id': project_id,
                'current_fingerprint': current_fingerprint, 'records': records,
                'omissions': [{'record_id': record_id, 'reason': 'byte_budget'}
                              for record_id in sorted(omissions)],
            }, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode('utf-8')

        payload = serialize(selected, omitted)
        if len(payload) > byte_budget:
            raise RequiredContextOverflow(len(payload), byte_budget, ids, len(omitted))
        for record in optional:
            candidate = selected + [_record_object(record)]
            remaining = omitted - {record.record_id}
            proposed = serialize(candidate, remaining)
            if len(proposed) <= byte_budget:
                selected, omitted, payload = candidate, remaining, proposed
        return ContextBundle(payload, tuple(record['record_id'] for record in selected),
                             tuple(Omission(record_id) for record_id in sorted(omitted)),
                             len(matches), store.config.max_results)
