from pathlib import Path
import tempfile

from episodic_memory import CheckpointStore, EventInput, SourceRef
from record_support import RecordTest


class CheckpointTest(RecordTest):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='.p1d-test-', dir=Path.cwd())
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'checkpoints.db'
        self.store = CheckpointStore(self.path)
        self.addCleanup(self.store.close)
        self.store.create_project('alpha', 'synthetic:alpha')
        self.store.create_episode('alpha', 'early')
        self.event = self.store.append_events('alpha', 'early', [EventInput(
            'source', 'instruction', 'Do not send telemetry. Keep timeout at 250 ms. 😀é')]).events[0]
        self.sources = (SourceRef(self.event.event_id),)
        self.store.put_records('alpha', [self.item()])

    def checkpoint(self, checkpoint_id='cp1', **changes):
        fields = dict(expected_generation=0, expected_last_sequence=1, record_ids=['one'],
                      pending_steps=['verify timeout'], caller_state={'next': 'apply'},
                      repository_fingerprint='rev1')
        fields.update(changes)
        return self.store.checkpoint('alpha', 'early', checkpoint_id, **fields)

    def resume(self, **changes):
        return self.store.resume('alpha', 'early', 'rev1', **changes)
