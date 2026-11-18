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
