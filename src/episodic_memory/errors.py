"""Public, payload-free storage errors. No underlying SQLite messages are exposed."""


class MemoryRuntimeError(Exception):
    """Base for expected runtime failures (separate from built-in MemoryError)."""


class InvalidInput(MemoryRuntimeError):
    """Malformed input, identifier, type, or configuration."""


class BudgetExceeded(MemoryRuntimeError):
    """A request exceeds a configured resource limit."""


class IdempotencyConflict(MemoryRuntimeError):
    """A previously committed key was reused with different caller fields."""


class SequenceConflict(MemoryRuntimeError):
    """New writes were requested against a stale episode boundary."""


class ProjectMismatch(MemoryRuntimeError):
    """A reference exists only outside the requested project."""


class SchemaIncompatible(MemoryRuntimeError):
    """Database, API, or event format is unsupported."""


class CapabilityMissing(MemoryRuntimeError):
    """The interpreter or SQLite cannot provide a required capability."""


class StorageBusy(MemoryRuntimeError):
    """SQLite could not acquire a lock within the configured wait."""


class StorageCorrupt(MemoryRuntimeError):
    """Detected corruption; canonical state is never repaired automatically."""


class StorageFailure(MemoryRuntimeError):
    """Other storage failure; no successful commit is asserted."""


class IneligibleRecord(MemoryRuntimeError):
    """A mandatory record is not eligible under the selected context policy."""

    def __init__(self, record_id: str, reason: str) -> None:
        self.record_id = record_id
        self.reason = reason
        super().__init__('mandatory record is ineligible')


class RequiredContextOverflow(BudgetExceeded):
    """Required records plus the complete omission envelope do not fit; no bundle."""

    def __init__(self, required_bytes: int, provided_bytes: int,
                 mandatory_ids: tuple[str, ...], omitted_count: int) -> None:
        self.required_bytes = required_bytes
        self.provided_bytes = provided_bytes
        self.mandatory_ids = mandatory_ids
        self.omitted_count = omitted_count
        super().__init__('required context exceeds byte budget')


class CheckpointMissing(MemoryRuntimeError):
    """No checkpoint is committed for the requested episode."""


class StaleCheckpoint(MemoryRuntimeError):
    """Repository or selected record eligibility changed; reconciliation required."""


class GenerationConflict(MemoryRuntimeError):
    """The committed checkpoint generation differs from the caller expectation."""
