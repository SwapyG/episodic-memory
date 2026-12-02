"""P4F: explicit verification scope, without changing native memory policy."""
import unittest
from unittest.mock import patch

from episodic_memory import (ContextAssembler, EventInput, RecordInput, SourceRef,
    BudgetExceeded, IneligibleRecord, InvalidInput, ProjectMismatch, StaleCheckpoint)
from episodic_memory_codex import Adapter, encoded
from test_codex_adapter import Client, record
import test_codex_checkpoint_acceptance as acceptance


class FreshnessScope(unittest.TestCase):
    setUp = acceptance.CheckpointAcceptance.setUp
    git = acceptance.CheckpointAcceptance.git

    def write(self, rid='pending', wording='Maintenance is pending.'):
        return self.adapter.call('memory_record', record(rid, wording))

    def search(self, query='maintenance', **kwargs):
        return self.adapter.call('memory_search', {'query': query, **kwargs})

    def native(self, rid, fingerprint=None, state='active', project=None, wording='Maintenance is pending.'):
        project = project or self.adapter.project
        with self.adapter.open() as store:
            store.create_episode(project, rid)
            event = store.append_events(project, rid, [EventInput('source', 'instruction', wording)]).events[0]
            return store.put_records(project, [RecordInput(rid, 'requirement', wording,
                (SourceRef(event.event_id),), state=state, repository_fingerprint=fingerprint)])[0]

    def save(self):
        return self.adapter.call('memory_checkpoint', {'action': 'save', 'task_id': 'maintenance',
            'checkpoint_id': 'first', 'expected_generation': 0, 'record_ids': ['pending'],
            'pending_steps': ['Review source'], 'state': {'progress': 'pending'}, 'reviewed': True})

    def assert_scope(self, result, group, rid, state='active', revision='unverified'):
        scope = result['verification_scope']
        self.assertEqual(scope['format_version'], 1)
        self.assertEqual(scope['semantic_freshness'], 'unverified')
        self.assertEqual(scope['factual_truth'], 'unverified')
        self.assertEqual(scope['reliance'], 'review_current_sources')
        self.assertEqual(scope['revision_scope'], 'stored_fingerprint_vs_observed_HEAD_only')
        entries = [r for r in scope['records'][group] if r['record_id'] == rid]
        self.assertEqual(entries, [{'record_id': rid, 'lifecycle_state': state,
                                    'revision_compatibility': revision}])

    def test_null_fingerprint_and_unchanged_source_remain_unverified(self):
        written = self.write()
        self.assert_scope(written, 'record', 'pending')
        self.assertIsNone(written['verification_scope']['observed_repository_fingerprint'])
        result = self.search()
        item = result['active_context']['records'][0]
        self.assertIsNone(item['repository_fingerprint'])
        self.assertFalse(item['stale'])
        self.assert_scope(result, 'active_context', 'pending')
        self.assertEqual(result, self.search())

    def test_committed_source_change_does_not_verify_assertion_or_bypass_checkpoint(self):
        self.write(); self.save()
        before = self.search()
        self.source.write_text('Maintenance is completed.\n')
        self.git('add', 'requirement.txt'); self.git('commit', '--quiet', '-m', 'Complete maintenance')
        after = self.search()
        self.assertEqual(before['active_context']['records'], after['active_context']['records'])
        self.assertNotEqual(before['active_context']['current_fingerprint'], after['active_context']['current_fingerprint'])
        self.assert_scope(after, 'active_context', 'pending')
        with self.assertRaises(StaleCheckpoint):
            self.adapter.call('memory_checkpoint', {'action': 'resume', 'task_id': 'maintenance'})

    def test_bound_match_is_only_head_equality_even_with_dirty_source(self):
        head = self.adapter.fingerprint()
        self.native('bound', head)
        self.source.write_text('Changed but not committed.\n')
        result = self.search()
        self.assert_scope(result, 'active_context', 'bound', revision='match')
        self.assertEqual(result['verification_scope']['observed_repository_fingerprint'], head)
        self.assertFalse(result['active_context']['records'][0]['stale'])

    def test_mismatch_excluded_but_explicit_history_and_native_opt_in_preserved(self):
        old = self.adapter.fingerprint(); self.native('bound', old)
        self.git('commit', '--allow-empty', '--quiet', '-m', 'New revision')
        head = self.adapter.fingerprint()
        result = self.search(history_ids=['bound'])
        self.assertEqual(result['active_context']['records'], [])
        self.assertEqual(result['verification_scope']['records']['active_context'], [])
        self.assert_scope(result, 'explicit_history', 'bound', revision='mismatch')
        with self.adapter.open() as store:
            self.assertEqual(store.retrieve(self.adapter.project, 'maintenance', current_fingerprint=head), ())
            matches = store.retrieve(self.adapter.project, 'maintenance', current_fingerprint=head, include_stale=True)
            self.assertEqual([m.record.record_id for m in matches], ['bound'])
            self.assertTrue(matches[0].stale)
            with self.assertRaises(IneligibleRecord):
                ContextAssembler(store).assemble_context(self.adapter.project, 'maintenance',
                    mandatory_ids=['bound'], current_fingerprint=head)

    def test_unborn_sentinel_does_not_claim_revision_verification(self):
        self.native('unborn-bound', 'unborn')
        with patch.object(self.adapter, 'fingerprint', return_value='unborn'):
            result = self.search()
        self.assert_scope(result, 'active_context', 'unborn-bound')
        self.assertIsNone(result['verification_scope']['observed_repository_fingerprint'])
        self.assertEqual(result['active_context']['current_fingerprint'], 'unborn')

    def test_supersession_retains_text_provenance_lineage_and_history_labels(self):
        old = self.write()['record']
        args = {**record('complete', 'Maintenance is completed; do not repeat.'), 'supersedes': 'pending'}
        replacement = self.adapter.call('memory_supersede', args)
        self.assert_scope(replacement, 'record', 'complete')
        result = self.search(history_ids=['pending', 'complete'])
        self.assertEqual([r['record_id'] for r in result['active_context']['records']], ['complete'])
        prior, current = result['explicit_history']
        self.assertEqual(prior['text'], old['text'])
        self.assertEqual(prior['sources'], old['sources'])
        self.assertEqual(prior['provenance'], old['provenance'])
        self.assertEqual(prior['superseded_by'], 'complete')
        self.assertEqual(current['supersedes'], 'pending')
        self.assert_scope(result, 'explicit_history', 'pending', state='superseded')
        self.assert_scope(result, 'explicit_history', 'complete')
        replay = self.write()
        self.assertTrue(replay['replayed'])
        self.assert_scope(replay, 'record', 'pending', state='superseded')

    def test_provisional_history_does_not_become_active(self):
        self.native('proposal', state='provisional')
        result = self.search(history_ids=['proposal'])
        self.assertEqual(result['active_context']['records'], [])
        self.assert_scope(result, 'explicit_history', 'proposal', state='provisional')

    def test_project_isolation_and_unknown_history_fail_closed(self):
        with self.adapter.open() as store:
            store.create_project('foreign', 'synthetic:foreign')
        self.native('foreign-memory', project='foreign')
        result = self.search()
        self.assertNotIn('foreign-memory', encoded(result).decode())
        self.assertEqual(result['verification_scope']['records']['active_context'], [])
        for rid, error in (('foreign-memory', ProjectMismatch), ('missing', InvalidInput)):
            with self.subTest(rid=rid), self.assertRaises(error):
                self.search(history_ids=[rid])

    def test_exact_context_bytes_budget_selection_and_single_head_observation(self):
        for rid in ('a', 'b', 'c'):
            self.write(rid, 'Maintenance éclair 界 ' * 10)
        head = self.adapter.fingerprint()
        with self.adapter.open() as store:
            full = ContextAssembler(store).assemble_context(self.adapter.project, 'maintenance', current_fingerprint=head)
            for budget in (full.serialized_bytes, full.serialized_bytes - 1):
                expected = ContextAssembler(store).assemble_context(self.adapter.project, 'maintenance',
                    current_fingerprint=head, byte_budget=budget)
                with patch.object(self.adapter, 'fingerprint', side_effect=[head]) as fingerprint:
                    result = self.search(byte_budget=budget)
                fingerprint.assert_called_once_with()
                self.assertEqual(encoded(result['active_context']), expected.payload)
                self.assertLessEqual(len(encoded(result['active_context'])), budget)
                self.assertEqual([r['record_id'] for r in result['verification_scope']['records']['active_context']],
                                 list(expected.record_ids))

    def test_metadata_preserves_separate_context_and_history_snapshot_states(self):
        self.write()
        original = self.adapter.provenance
        changed = False

        def during_provenance(store, item):
            nonlocal changed
            if not changed:
                changed = True
                Adapter(self.root).call('memory_supersede',
                    {**record('complete', 'Maintenance is completed.'), 'supersedes': 'pending'})
            return original(store, item)

        with patch.object(self.adapter, 'provenance', side_effect=during_provenance):
            result = self.search(history_ids=['pending'])
        self.assert_scope(result, 'active_context', 'pending', state='active')
        self.assert_scope(result, 'explicit_history', 'pending', state='superseded')
        self.assertEqual(result['explicit_history'][0]['superseded_by'], 'complete')

    def test_metadata_counts_in_total_utf8_response_boundary_without_truncation(self):
        self.write(wording='Maintenance éclair 界 must be reviewed.')
        result = self.search()
        size = len(encoded(result))
        old_size = len(encoded({k: v for k, v in result.items() if k != 'verification_scope'}))
        self.assertGreater(size, old_size)
        with patch('episodic_memory_codex.MAX_RESPONSE', size):
            self.assertEqual(result, self.search())
        with patch('episodic_memory_codex.MAX_RESPONSE', size - 1):
            with self.assertRaisesRegex(BudgetExceeded, '^response exceeds limit$'):
                self.search()

    def test_candidate_and_history_caps_bound_metadata(self):
        for n in range(51):
            self.native(f'r{n:03}' + 'x' * 124, wording='Maintenance.')
        history_ids = [f'h{n}' + 'x' * 78 for n in range(5)]
        for rid in history_ids:
            self.native(rid, wording='Historical-only.')
        result = self.search(history_ids=history_ids)
        groups = result['verification_scope']['records']
        self.assertEqual(len(groups['active_context']), 50)
        self.assertEqual(len(groups['explicit_history']), 5)
        self.assertLess(len(encoded(result['verification_scope'])), 16384)
        self.assertLessEqual(len(encoded(result)), 131072)
        with self.assertRaises(InvalidInput):
            self.search(history_ids=history_ids + [history_ids[0]])

    def test_status_and_checkpoint_do_not_certify_selected_assertions(self):
        self.write()
        status = self.adapter.call('memory_status', {})
        self.assertEqual(status['health'], 'checked')
        self.assertEqual(status['verification_scope']['semantic_freshness'], 'unverified')
        self.assertEqual(status['verification_scope']['records'], {})
        saved = self.save()
        self.assertEqual(saved['verification_scope']['records'], {})
        result = self.adapter.call('memory_checkpoint', {'action': 'resume', 'task_id': 'maintenance'})
        self.assertTrue(result['compatibility']['tracked_state_verified'])
        self.assertEqual(result['state'], {'progress': 'pending'})
        self.assert_scope(result, 'selected', 'pending')

    def test_public_stdio_fresh_process_search_and_resume_preserve_scope(self):
        client = Client(self.root)
        try:
            self.assert_scope(client.call('memory_record', record('pending', 'Maintenance pending.')), 'record', 'pending')
            self.save()
        finally:
            client.close()
        restarted = Client(self.root)
        try:
            self.assert_scope(restarted.call('memory_search', {'query': 'maintenance'}), 'active_context', 'pending')
            result = restarted.call('memory_checkpoint', {'action': 'resume', 'task_id': 'maintenance'})
            self.assert_scope(result, 'selected', 'pending')
            self.assertTrue(result['compatibility']['tracked_state_verified'])
        finally:
            restarted.close()
