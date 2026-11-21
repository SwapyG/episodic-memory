"""P1B fixtures independent of production DDL and ranking calculations."""

from pathlib import Path
import tempfile
import unittest

from episodic_memory import EventInput, RecordInput, RecordStore, SourceRef


class RecordTest(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(prefix='.p1b-test-', dir=Path.cwd())
        self.addCleanup(self.directory.cleanup)
        self.path = Path(self.directory.name) / 'records.db'
        self.store = RecordStore(self.path)
        self.addCleanup(self.store.close)
        self.store.create_project('alpha', 'synthetic:alpha')
        self.store.create_episode('alpha', 'early')
        self.event = self.store.append_events('alpha', 'early', [EventInput(
            'constraint', 'instruction', 'Do not send telemetry. Keep timeout at 250 ms. 😀é\x00end'
        )]).events[0]
        self.sources = (SourceRef(self.event.event_id),)

    def item(self, record_id='one', wording='Do not send telemetry. Keep timeout at 250 ms.', **fields):
        return RecordInput(record_id, 'requirement', wording, self.sources, **fields)

    def foreign(self):
        self.store.create_project('beta', 'synthetic:beta')
        self.store.create_episode('beta', 'early')
        return self.store.append_events('beta', 'early', [EventInput('foreign', 'note', 'foreign source')]).events[0]
