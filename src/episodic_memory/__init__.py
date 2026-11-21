"""Offline source events and explicit structured records; no agent or model layer."""

from .errors import (
    BudgetExceeded, CapabilityMissing, IdempotencyConflict, InvalidInput,
    MemoryRuntimeError, ProjectMismatch, SchemaIncompatible, SequenceConflict,
    StorageBusy, StorageCorrupt, StorageFailure, IneligibleRecord, RequiredContextOverflow,
)
from .store import Store
from .types import AppendResult, Config, Event, EventInput, EventKind

from .record_types import (
    Record, RecordConfig, RecordInput, RecordKind, RecordState, Polarity,
    SourceRef, RetrievalMatch,
)
from .records import RecordStore
from ._record_database import upgrade_to_records

from .context import ContextAssembler, ContextBundle, Omission

from .checkpoints import CheckpointStore
from .checkpoint_types import Checkpoint, ResumeCursor, ResumeResult
from ._checkpoint_database import upgrade_to_checkpoints
from .errors import CheckpointMissing, StaleCheckpoint, GenerationConflict

__version__ = '0.4.0'
__all__ = [
    'CheckpointStore', 'Checkpoint', 'ResumeCursor', 'ResumeResult', 'upgrade_to_checkpoints',
    'CheckpointMissing', 'StaleCheckpoint', 'GenerationConflict',
    'ContextAssembler', 'ContextBundle', 'Omission', 'IneligibleRecord', 'RequiredContextOverflow',
    'RecordStore', 'RecordConfig', 'RecordInput', 'Record', 'RecordKind',
    'RecordState', 'Polarity', 'SourceRef', 'RetrievalMatch', 'upgrade_to_records',
    'Store', 'Config', 'EventInput', 'Event', 'EventKind', 'AppendResult',
    'MemoryRuntimeError', 'InvalidInput', 'BudgetExceeded', 'IdempotencyConflict',
    'SequenceConflict', 'ProjectMismatch', 'SchemaIncompatible',
    'CapabilityMissing', 'StorageBusy', 'StorageCorrupt', 'StorageFailure',
]
