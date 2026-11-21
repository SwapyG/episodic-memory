"""Explicit record metadata; no extraction or semantic inference."""

from dataclasses import dataclass
from typing import Literal

from .errors import BudgetExceeded, InvalidInput
from .types import Config, identifier, integer, text

RecordKind = Literal['constraint', 'fact', 'decision', 'note', 'requirement', 'observation', 'hypothesis']
Polarity = Literal['affirmed', 'negated', 'unknown']
RecordState = Literal['active', 'provisional', 'superseded']
RECORD_KINDS = ('constraint', 'fact', 'decision', 'note', 'requirement', 'observation', 'hypothesis')
POLARITIES = ('affirmed', 'negated', 'unknown')


@dataclass(frozen=True, slots=True)
class RecordConfig(Config):
    """P1A limits plus configurable downward query/result ceilings."""

    max_query_bytes: int = 1024
    max_results: int = 50

    def __post_init__(self) -> None:
        Config.__post_init__(self)
        integer(self.max_query_bytes, 1, 1024)
        integer(self.max_results, 1, 50)


@dataclass(frozen=True, slots=True)
class SourceRef:
    """Whole event if both offsets are None; otherwise [start,end) code points.

    Offsets index the exact Python source string, not UTF-8 bytes or graphemes.
    A record may refer to each source event once, with one nonempty span or whole event.
    """

    event_id: str
    start: int | None = None
    end: int | None = None

    def validate(self) -> None:
        identifier(self.event_id)
        if self.start is None and self.end is None:
            return
        integer(self.start, 0, 65536)
        integer(self.end, 1, 65536)
        if self.start >= self.end:
            raise InvalidInput('source span must be nonempty and increasing')


@dataclass(frozen=True, slots=True)
class RecordInput:
    """Caller assertion, not verified truth. Only explicit replacement changes state."""

    record_id: str
    kind: RecordKind
    text: str
    sources: tuple[SourceRef, ...]
    polarity: Polarity = 'unknown'
    state: Literal['active', 'provisional'] = 'active'
    repository_fingerprint: str | None = None
    supersedes: str | None = None

    def validate(self) -> None:
        identifier(self.record_id)
        if self.kind not in RECORD_KINDS or self.polarity not in POLARITIES:
            raise InvalidInput('invalid record kind or polarity')
        if self.state not in ('active', 'provisional'):
            raise InvalidInput('new record must be active or provisional')
        text(self.text, 65536)
        if not isinstance(self.sources, tuple) or not self.sources:
            raise InvalidInput('nonempty tuple of SourceRef required')
        if len(self.sources) > 100:
            raise BudgetExceeded('source count exceeds limit')
        seen: set[str] = set()
        for source in self.sources:
            if not isinstance(source, SourceRef):
                raise InvalidInput('SourceRef required')
            source.validate()
            if source.event_id in seen:
                raise InvalidInput('duplicate source event')
            seen.add(source.event_id)
        if self.repository_fingerprint is not None:
            text(self.repository_fingerprint, 256, nonempty=True)
        if self.supersedes is not None:
            identifier(self.supersedes)
            if self.supersedes == self.record_id or self.state != 'active':
                raise InvalidInput('replacement must be active with a distinct ID')


@dataclass(frozen=True, slots=True)
class Record:
    """Stored text and lineage, including historical state; not a current-fact claim."""

    project_id: str
    record_id: str
    kind: RecordKind
    text: str
    polarity: Polarity
    state: RecordState
    repository_fingerprint: str | None
    sources: tuple[SourceRef, ...]
    supersedes: str | None
    superseded_by: str | None


@dataclass(frozen=True, slots=True)
class RetrievalMatch:
    """Lower BM25 scores rank first. Stale/provisional evidence is opt-in."""

    record: Record
    score: float
    stale: bool
