"""Offline episodic-memory event storage. P1A only; no retrieval or agent layer."""

from .errors import (
    BudgetExceeded, CapabilityMissing, IdempotencyConflict, InvalidInput,
    MemoryRuntimeError, ProjectMismatch, SchemaIncompatible, SequenceConflict,
    StorageBusy, StorageCorrupt, StorageFailure,
)
from .store import Store
from .types import AppendResult, Config, Event, EventInput, EventKind

__version__ = '0.1.0'
__all__ = [
    'Store', 'Config', 'EventInput', 'Event', 'EventKind', 'AppendResult',
    'MemoryRuntimeError', 'InvalidInput', 'BudgetExceeded', 'IdempotencyConflict',
    'SequenceConflict', 'ProjectMismatch', 'SchemaIncompatible',
    'CapabilityMissing', 'StorageBusy', 'StorageCorrupt', 'StorageFailure',
]
