from dataclasses import replace
import sqlite3

from episodic_memory import (
    BudgetExceeded, EventInput, InvalidInput, ProjectMismatch, RecordInput,
    RecordStore, SourceRef, StorageCorrupt,
)
from record_support import RecordTest


class B01Records(RecordTest):
    def test_exact_roundtrip_categories_polarities_and_sources(self):
        kinds = ('requirement', 'decision', 'observation', 'hypothesis', 'constraint', 'fact', 'note')
        for index, kind in enumerate(kinds):
            for polarity in ('affirmed', 'negated', 'unknown'):
                key = f'{index}-{polarity}'
                item = RecordInput(key, kind, self.event.payload, self.sources, polarity)
                result = self.store.put_records('alpha', [item])[0]
                self.assertEqual(result.text.encode(), self.event.payload.encode())
                self.assertEqual((result.kind, result.polarity, result.state), (kind, polarity, 'active'))
                self.assertEqual(result.sources, self.sources)
                self.assertEqual(self.store.get_record('alpha', key), result)
        self.store.close()
        with RecordStore(self.path) as reopened:
            self.assertEqual(reopened.get_record('alpha', '0-negated').text, self.event.payload)
            self.assertEqual(reopened.read_events('alpha', 'early'), (self.event,))

    def test_missing_and_foreign_sources_are_atomic(self):
        foreign = self.foreign()
        for ref, error in ((SourceRef('missing'), InvalidInput), (SourceRef(foreign.event_id), ProjectMismatch)):
            with self.subTest(error=error.__name__):
                with self.assertRaises(error):
                    self.store.put_records('alpha', [self.item('good'), replace(self.item('bad'), sources=(ref,))])
                self.assertEqual(self.store.retrieve('alpha', 'telemetry'), ())
                self.assertEqual(self.store._connection.execute('SELECT COUNT(*) FROM records').fetchone()[0], 0)
                self.store.check_integrity()

    def test_span_code_points_and_bounds(self):
        payload = self.event.payload
        start = payload.index('😀')
        span = SourceRef(self.event.event_id, start, start + 2)
        record = self.store.put_records('alpha', [replace(self.item(), sources=(span,))])[0]
        self.assertEqual(payload[record.sources[0].start:record.sources[0].end], '😀é')
        for start, end in ((None, 1), (0, None), (-1, 1), (1, 1), (2, 1), (0, len(payload)+1), (True, 2), (0, 1.5)):
            with self.subTest(start=start, end=end):
                with self.assertRaises(InvalidInput):
                    self.store.put_records('alpha', [replace(self.item('bad'), sources=(SourceRef(self.event.event_id, start, end),))])
        end_span = SourceRef(self.event.event_id, payload.index('\x00'), len(payload))
        self.assertEqual(self.store.put_records('alpha', [replace(self.item('end'), sources=(end_span,))])[0].sources, (end_span,))

    def test_source_limits_duplicates_and_sorted_lineage(self):
        events = self.store.append_events('alpha', 'early', [EventInput(f's{i}', 'note', '') for i in range(100)]).events
        refs = tuple(SourceRef(e.event_id) for e in reversed(events))
        result = self.store.put_records('alpha', [replace(self.item('many'), sources=refs)])[0]
        self.assertEqual(tuple(s.event_id for s in result.sources), tuple(sorted(e.event_id for e in events)))
        for refs, error in (((), InvalidInput), (self.sources*2, InvalidInput),
                            (refs+self.sources, BudgetExceeded), ([self.sources[0]], InvalidInput),
                            (('bad',), InvalidInput)):
            with self.subTest(error=error.__name__):
                with self.assertRaises(error):
                    self.store.put_records('alpha', [replace(self.item('bad'), sources=refs)])

    def test_record_and_batch_byte_limits(self):
        for size in (0, 65535, 65536):
            record = self.store.put_records('alpha', [self.item(f'size-{size}', 'x'*size)])[0]
            self.assertEqual(len(record.text.encode()), size)
        self.store.put_records('alpha', [self.item('unicode', 'é'*32768)])
        for wording in ('x'*65537, 'é'*32768+'x'):
            with self.assertRaises(BudgetExceeded):
                self.store.put_records('alpha', [self.item('large', wording)])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('surrogate', '\ud800')])
        for count in (1, 100):
            self.assertEqual(len(self.store.put_records('alpha', [self.item(f'b{count}-{i}') for i in range(count)])), count)
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [])
        with self.assertRaises(BudgetExceeded):
            self.store.put_records('alpha', [self.item(str(i)) for i in range(101)])

    def test_invalid_metadata_duplicate_ids_and_scoped_identity(self):
        for changes in ({'kind':'bad'}, {'polarity':'true'}, {'state':'superseded'},
                        {'state':None}, {'repository_fingerprint':''}, {'record_id':'invalid id'}):
            with self.subTest(changes=changes):
                with self.assertRaises(InvalidInput):
                    self.store.put_records('alpha', [replace(self.item(), **changes)])
        self.store.put_records('alpha', [self.item()])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item()])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('dup'), self.item('dup')])
        foreign = self.foreign()
        beta = replace(self.item(wording='999 ms'), sources=(SourceRef(foreign.event_id),))
        self.store.put_records('beta', [beta, replace(beta, record_id='foreign-only')])
        self.assertIn('250', self.store.get_record('alpha', 'one').text)
        self.assertEqual(self.store.get_record('beta', 'one').text, '999 ms')
        with self.assertRaises(ProjectMismatch):
            self.store.get_record('alpha', 'foreign-only')

    def test_database_ownership_constraints_and_corrupt_source(self):
        foreign = self.foreign()
        self.store.put_records('alpha', [self.item()])
        c = self.store._connection
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute('INSERT INTO record_sources VALUES (?,?,?,?,?)', ('alpha', 'one', foreign.event_id, None, None))
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute('INSERT INTO record_sources VALUES (?,?,?,?,?)', ('alpha', 'missing', self.event.event_id, None, None))
        with self.assertRaises(sqlite3.IntegrityError):
            c.execute('UPDATE record_sources SET start=0, end=NULL')
        c.execute("UPDATE events SET payload='changed' WHERE project_id='alpha'")
        with self.assertRaises(StorageCorrupt):
            self.store.put_records('alpha', [self.item('new')])


class B04Supersession(RecordTest):
    def test_explicit_revision_preserves_history_and_negation(self):
        self.store.put_records('alpha', [self.item('old', 'Do not retry more than 3 times.', polarity='negated')])
        self.store.put_records('alpha', [self.item('new', 'Do not retry more than 5 times.', supersedes='old', polarity='negated')])
        old = self.store.get_record('alpha', 'old')
        new = self.store.get_record('alpha', 'new')
        self.assertEqual((old.state, old.text, old.superseded_by), ('superseded', 'Do not retry more than 3 times.', 'new'))
        self.assertEqual((new.state, new.supersedes), ('active', 'old'))
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha', 'retry')], ['new'])
        self.assertEqual(self.store.read_events('alpha', 'early'), (self.event,))
        self.store.check_integrity()

    def test_no_automatic_contradiction_resolution(self):
        self.store.put_records('alpha', [self.item('yes', 'Send telemetry.', polarity='affirmed'),
                                         self.item('no', 'Do not send telemetry.', polarity='negated'),
                                         self.item('unknown', 'Telemetry may be allowed.', polarity='unknown')])
        self.assertEqual({m.record.record_id for m in self.store.retrieve('alpha', 'telemetry')}, {'yes','no','unknown'})
        self.assertTrue(all(m.record.state == 'active' for m in self.store.retrieve('alpha', 'telemetry')))

    def test_invalid_foreign_duplicate_and_cyclic_targets(self):
        foreign = self.foreign()
        self.store.put_records('beta', [replace(self.item('foreign'), sources=(SourceRef(foreign.event_id),))])
        with self.assertRaises(ProjectMismatch):
            self.store.put_records('alpha', [self.item('new', supersedes='foreign')])
        for target in ('missing', 'new'):
            with self.assertRaises(InvalidInput):
                self.store.put_records('alpha', [self.item('new', supersedes=target)])
        self.store.put_records('alpha', [self.item('old')])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('a', supersedes='old'), self.item('b', supersedes='old')])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('a', supersedes='b'), self.item('b', supersedes='a')])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('new', state='provisional', supersedes='old')])
        self.store.put_records('alpha', [self.item('new', supersedes='old')])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('again', supersedes='old')])
        with self.assertRaises(InvalidInput):
            self.store.put_records('alpha', [self.item('old', supersedes='new')])

    def test_chain_and_provisional_promotion(self):
        self.store.put_records('alpha', [self.item('draft', state='provisional')])
        self.store.put_records('alpha', [self.item('accepted', supersedes='draft')])
        self.store.put_records('alpha', [self.item('revised', supersedes='accepted')])
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha', 'telemetry', include_provisional=True, include_stale=True)], ['revised'])
        self.assertEqual(self.store.get_record('alpha', 'accepted').supersedes, 'draft')
        self.assertEqual(self.store.get_record('alpha', 'accepted').superseded_by, 'revised')
