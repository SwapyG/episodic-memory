"""Immutable API values and strict input validation."""

from dataclasses import dataclass, fields
from datetime import datetime
from typing import Literal, Mapping
import re

from .errors import BudgetExceeded, InvalidInput, SchemaIncompatible

EventKind = Literal['instruction', 'observation', 'action', 'result', 'note']
KINDS = ('instruction', 'observation', 'action', 'result', 'note')
MAX_SEQUENCE = 2**63 - 1


def integer(value: object, low: int, high: int) -> None:
    if type(value) is not int or not low <= value <= high:
        raise InvalidInput('integer outside allowed range')


def identifier(value: object) -> None:
    if not isinstance(value, str) or re.fullmatch(
        r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', value, flags=re.ASCII
    ) is None:
        raise InvalidInput('invalid identifier')


def text(value: object, maximum: int, *, nonempty: bool = False) -> bytes:
    if not isinstance(value, str):
        raise InvalidInput('text required')
    try:
        encoded = value.encode('utf-8', errors='strict')
    except UnicodeEncodeError:
        raise InvalidInput('invalid Unicode') from None
    if nonempty and not encoded:
        raise InvalidInput('nonempty text required')
    if len(encoded) > maximum:
        raise BudgetExceeded('text exceeds byte limit')
    return encoded


def timestamp(value: str | None) -> None:
    if value is None:
        return
    if not isinstance(value, str) or re.fullmatch(
        r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z', value, re.ASCII
    ) is None:
        raise InvalidInput('timestamp must be UTC with six fractional digits')
    try:
        datetime.strptime(value, '%Y-%m-%dT%H:%M:%S.%fZ')
    except ValueError:
        raise InvalidInput('invalid calendar timestamp') from None


@dataclass(frozen=True, slots=True)
class Config:
    """P1A limits only. Hard ceilings cannot be raised by configuration."""

    max_event_bytes: int = 65536
    max_batch_events: int = 100
    busy_timeout_ms: int = 3000

    def __post_init__(self) -> None:
        integer(self.max_event_bytes, 1, 65536)
        integer(self.max_batch_events, 1, 100)
        integer(self.busy_timeout_ms, 0, 3000)

    @classmethod
    def from_mapping(cls, values: Mapping[str, object]) -> 'Config':
        """Parse config data, translating unknown keys to InvalidInput."""
        if not isinstance(values, Mapping) or set(values) - {f.name for f in fields(cls)}:
            raise InvalidInput('unknown configuration keys')
        return cls(**values)


@dataclass(frozen=True, slots=True)
class EventInput:
    """Caller fields; observed_at is source time, not sequence authority."""

    idempotency_key: str
    kind: EventKind
    payload: str
    source_ref: str | None = None
    observed_at: str | None = None
    repository_fingerprint: str | None = None
    schema_version: int = 1

    def validate(self, config: Config) -> None:
        identifier(self.idempotency_key)
        if not isinstance(self.kind, str) or self.kind not in KINDS:
            raise InvalidInput('invalid event kind')
        text(self.payload, config.max_event_bytes)
        if self.source_ref is not None:
            text(self.source_ref, 1024)
        if self.repository_fingerprint is not None:
            text(self.repository_fingerprint, 256, nonempty=True)
        timestamp(self.observed_at)
        if type(self.schema_version) is not int or self.schema_version != 1:
            raise SchemaIncompatible('unsupported event schema version')


@dataclass(frozen=True, slots=True)
class Event:
    """Committed exact text and metadata. payload_hash is SHA-256 UTF-8 hex."""

    project_id: str
    episode_id: str
    event_id: str
    sequence: int
    idempotency_key: str
    kind: EventKind
    payload: str
    source_ref: str | None
    observed_at: str | None
    ingested_at: str
    repository_fingerprint: str | None
    schema_version: int
    payload_hash: str


@dataclass(frozen=True, slots=True)
class AppendResult:
    """Events in request order; last_sequence is this batch's max, not live head."""

    events: tuple[Event, ...]
    last_sequence: int
