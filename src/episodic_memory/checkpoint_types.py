"""Versioned checkpoint values and bounded, non-executable JSON state."""

from dataclasses import dataclass
from hashlib import sha256
import json
import math

from .errors import BudgetExceeded, InvalidInput
from .record_types import Record
from .types import Event, MAX_SEQUENCE, identifier, integer, text


def canonical(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':'),
                      allow_nan=False).encode('utf-8')


def state_json(pending_steps: list[str] | tuple[str, ...], caller_state: dict) -> str:
    """At most 64 KiB combined JSON, 100 steps, 4096 nodes, depth 16.

    JSON integers are signed 64-bit; finite floats are permitted. Keys and strings
    retain exact Unicode. No pickles, class construction, or execution on decode.
    """
    if type(pending_steps) not in (list, tuple) or type(caller_state) is not dict:
        raise InvalidInput('steps and state must be a list/tuple and dict')
    if len(pending_steps) > 100:
        raise BudgetExceeded('pending step count exceeds limit')
    if any(type(step) is not str for step in pending_steps):
        raise InvalidInput('pending steps must be strings')
    nodes = 0
    string_bytes = 0

    def string(value: str) -> str:
        nonlocal string_bytes
        if len(value) > 65536:
            raise BudgetExceeded('state string exceeds limit')
        string_bytes += len(text(value, 65536))
        if string_bytes > 65536:
            raise BudgetExceeded('state text exceeds limit')
        return value

    def copy(value: object, depth: int) -> object:
        nonlocal nodes
        nodes += 1
        if nodes > 4096 or depth > 16:
            raise BudgetExceeded('state structure exceeds limit')
        if type(value) is str:
            return string(value)
        if value is None or type(value) is bool:
            return value
        if type(value) is int:
            integer(value, -MAX_SEQUENCE - 1, MAX_SEQUENCE)
            return value
        if type(value) is float and math.isfinite(value):
            return value
        if type(value) is list:
            if len(value) > 4096:
                raise BudgetExceeded('state structure exceeds limit')
            return [copy(item, depth + 1) for item in value]
        if type(value) is dict:
            if len(value) > 4096:
                raise BudgetExceeded('state structure exceeds limit')
            result = {}
            for key, item in value.items():
                if type(key) is not str:
                    raise InvalidInput('state keys must be strings')
                nodes += 1
                result[string(key)] = copy(item, depth + 1)
            return result
        raise InvalidInput('unsupported JSON state value')

    result = canonical(copy({'pending_steps': list(pending_steps), 'caller_state': caller_state}, 0))
    if len(result) > 65536:
        raise BudgetExceeded('serialized continuation state exceeds limit')
    return result.decode('utf-8')


def record_ids(values: list[str] | tuple[str, ...]) -> tuple[str, ...]:
    if type(values) not in (list, tuple):
        raise InvalidInput('record IDs must be a list or tuple')
    if len(values) > 100:
        raise BudgetExceeded('checkpoint reference input exceeds limit')
    for value in values:
        identifier(value)
    result = tuple(sorted(set(values)))
    if len(result) > 50:
        raise BudgetExceeded('checkpoint record count exceeds limit')
    return result


@dataclass(frozen=True, slots=True)
class Checkpoint:
    project_id: str
    episode_id: str
    checkpoint_id: str
    generation: int
    last_sequence: int
    record_ids: tuple[str, ...]
    state_json: str
    repository_fingerprint: str
    format_version: int
    boundary_event_id: str | None
    boundary_payload_hash: str | None
    payload_hash: str

    @property
    def caller_state(self) -> dict:
        """Return a fresh JSON value; mutation cannot alter the checkpoint."""
        return json.loads(self.state_json)['caller_state']

    @property
    def pending_steps(self) -> tuple[str, ...]:
        return tuple(json.loads(self.state_json)['pending_steps'])

    @property
    def payload(self) -> bytes:
        """Canonical format-1 unsigned envelope covered by payload_hash."""
        return canonical({
            'format_version': self.format_version, 'project_id': self.project_id,
            'episode_id': self.episode_id, 'checkpoint_id': self.checkpoint_id,
            'generation': self.generation, 'last_sequence': self.last_sequence,
            'record_ids': self.record_ids, 'continuation': json.loads(self.state_json),
            'repository_fingerprint': self.repository_fingerprint,
            'boundary_event_id': self.boundary_event_id,
            'boundary_payload_hash': self.boundary_payload_hash,
        })

    def digest(self) -> str:
        payload = self.payload
        if len(payload) > 98304:
            raise BudgetExceeded('checkpoint envelope exceeds limit')
        return sha256(payload).hexdigest()


@dataclass(frozen=True, slots=True)
class ResumeCursor:
    """Caller-held pagination coordinates, not an authenticated capability."""

    project_id: str
    episode_id: str
    checkpoint_id: str
    generation: int
    after_sequence: int
    through_sequence: int


@dataclass(frozen=True, slots=True)
class ResumeResult:
    checkpoint: Checkpoint
    records: tuple[Record, ...]
    events: tuple[Event, ...]
    replay_until_sequence: int
    next_cursor: ResumeCursor | None
