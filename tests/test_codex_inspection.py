"""Bounded read-only discovery/inspection, distinct from relevance retrieval."""
import json
import sqlite3
import unittest
from unittest.mock import patch

from episodic_memory import (BudgetExceeded, EventInput, InvalidInput, ProjectMismatch,
    RecordInput, SourceRef, SchemaIncompatible, StorageFailure, Store)
from episodic_memory_codex import Adapter, encoded, TOOLS
from test_codex_adapter import Client, record
import test_codex_freshness as freshness


class InspectionTests(unittest.TestCase):
    setUp = freshness.FreshnessScope.setUp
    git = freshness.FreshnessScope.git
    native = freshness.FreshnessScope.native
    write = freshness.FreshnessScope.write

    def inventory(self, **args):
        return self.adapter.call('memory_inventory', args)

    def inspect(self, rid, **args):
        return self.adapter.call('memory_inspect', {'record_id': rid, **args})

    def dump(self):
        with sqlite3.connect(self.adapter.path.as_uri() + '?mode=ro', uri=True) as db:
            return '\n'.join(db.iterdump())

    def ids(self, result):
        return [r['record_id'] for r in result['records']]

    def assert_unverified(self, result, section):
        scope = result['verification_scope']
        self.assertIsNone(scope['observed_repository_fingerprint'])
        self.assertEqual(scope['semantic_freshness'], 'unverified')
        self.assertEqual(scope['factual_truth'], 'unverified')
        self.assertEqual(scope['reliance'], 'review_current_sources')
        rows = result['records'] if section == 'inventory' else [result['record']]
        self.assertEqual(scope['records'][section], [
            {'record_id': r['record_id'], 'lifecycle_state': r['state'],
             'revision_compatibility': 'unverified'} for r in rows])

    def test_empty_inventory_is_explicit_exhausted_and_read_only(self):
        before = self.dump()
        result = self.inventory()
        self.assertEqual(result['records'], [])
        self.assertEqual(result['scanned_count'], 0)
        self.assertTrue(result['exhausted'])
        self.assertIsNone(result['next_cursor'])
        self.assertEqual(result['consistency'], 'per_page_snapshot_not_cross_page')
        self.assert_unverified(result, 'inventory')
        self.assertEqual(before, self.dump())

    def test_single_discovery_has_only_metadata_and_no_fts_dependency(self):
        self.write('opaque-id', 'Unrelated body not for inventory.')
        self.assertEqual(self.adapter.call('memory_search', {'query': 'opaque-id'})['active_context']['records'], [])
        result = self.inventory()
        self.assertEqual(self.ids(result), ['opaque-id'])
        self.assertEqual(set(result['records'][0]),
            {'record_id', 'kind', 'polarity', 'state', 'repository_fingerprint'})
        self.assertNotIn('Unrelated body', encoded(result).decode())
        self.assert_unverified(result, 'inventory')

    def test_multiple_pages_have_binary_order_no_duplicates_and_exact_exhaustion(self):
        ids = ['A', 'a', 'a.0'] + [f'r{n:03}' for n in range(54)]
        for rid in reversed(ids): self.native(rid)
        first = self.inventory()
        self.assertEqual(first, self.inventory())
        self.assertEqual(len(first['records']), 50)
        self.assertFalse(first['exhausted'])
        self.assertLessEqual(len(first['next_cursor'].encode()), 1024)
        second = self.inventory(cursor=first['next_cursor'])
        self.assertEqual(self.ids(first) + self.ids(second), sorted(ids))
        self.assertTrue(second['exhausted'])
        self.assertIsNone(second['next_cursor'])

    def test_page_size_and_response_budget_validation(self):
        self.native('a'); self.native('b')
        self.assertEqual(len(self.inventory(limit=1)['records']), 1)
        self.assertEqual(len(self.inventory(limit=50)['records']), 2)
        for value in (0, -1, 51, True, False, 1.0, '1', None, []):
            with self.subTest(limit=value), self.assertRaises(InvalidInput):
                self.inventory(limit=value)
        for value in (0, 1023, 131073, True, 2048.0, '4096', None):
            with self.subTest(budget=value), self.assertRaises(InvalidInput):
                self.inventory(byte_budget=value)
            with self.assertRaises(InvalidInput): self.inspect('a', byte_budget=value)
        for args in ({'state': None}, {'state': []}, {'state': 'current'}, {'order': 'desc'},
                     {'order': True}, {'project_id': 'foreign'}, {'text': True}):
            with self.subTest(args=args), self.assertRaises(InvalidInput): self.inventory(**args)

    def test_lifecycle_filters_and_empty_filtered_pages_continue(self):
        self.write('a')
        self.adapter.call('memory_supersede', {**record('b', 'Maintenance revised.'), 'supersedes': 'a'})
        self.native('c', state='provisional')
        expected = {'active': ['b'], 'superseded': ['a'], 'provisional': ['c'], 'all': ['a', 'b', 'c']}
        for state, wanted in expected.items():
            seen = []; cursor = None
            for page in range(3):
                result = self.inventory(state=state, limit=1, **({'cursor': cursor} if cursor else {}))
                seen += self.ids(result)
                self.assertEqual(result['scanned_count'], 1)
                self.assert_unverified(result, 'inventory')
                cursor = result['next_cursor']
                self.assertEqual(result['exhausted'], page == 2)
            self.assertEqual(seen, wanted)
        page = self.inventory(state='provisional', limit=1)
        self.assertEqual(page['records'], [])
        self.assertIsNotNone(page['next_cursor'])
        self.assertFalse(page['exhausted'])

    def test_foreign_records_cursors_and_exact_ids_fail_closed(self):
        with self.adapter.open() as store: store.create_project('foreign', 'synthetic:foreign')
        self.native('foreign-only', project='foreign', wording='foreign-body')
        self.native('a'); self.native('b')
        result = self.inventory(limit=1)
        self.assertNotIn('foreign', encoded(result).decode())
        cursor = json.loads(result['next_cursor']); cursor['project_id'] = 'foreign'
        with self.assertRaises(ProjectMismatch): self.inventory(limit=1, cursor=encoded(cursor).decode())
        with self.assertRaises(ProjectMismatch): self.inspect('foreign-only')
        with self.assertRaises(InvalidInput): self.inspect('nonexistent')
        with self.assertRaises(InvalidInput):
            self.adapter.call('memory_inspect', {'record_id': 'a', 'project_id': 'foreign'})

    def test_cursor_malformed_oversized_noncanonical_and_unsupported(self):
        self.native('a'); self.native('b')
        valid = self.inventory(limit=1)['next_cursor']
        for value in ('', '{', '[]', 'null', '{}', 3, True, None, '\ud800',
                      ' ' + valid, valid[:-1] + ',"format_version":1}'):
            with self.subTest(cursor=repr(value)), self.assertRaises(InvalidInput):
                self.inventory(cursor=value)
        for value in ('x' * 1025, '界' * 342):
            with self.assertRaises(BudgetExceeded): self.inventory(cursor=value)
        for key, value in [('format_version', 2), ('format_version', True), ('after_id', ''),
                           ('after_id', 'not-present'), ('after_id', 5), ('order', 'desc'), ('state', 'active')]:
            data = json.loads(valid); data[key] = value
            with self.subTest(key=key, value=value), self.assertRaises(InvalidInput):
                self.inventory(cursor=encoded(data).decode())
        with self.assertRaises(InvalidInput): self.inventory(cursor=valid, state='active')

    def test_valid_cursor_is_a_position_not_authenticated_history(self):
        for rid in ('a', 'b', 'c', 'd'): self.native(rid)
        cursor = json.loads(self.inventory(limit=1)['next_cursor'])
        cursor['after_id'] = 'c'
        result = self.inventory(cursor=encoded(cursor).decode(), limit=2)
        self.assertEqual(self.ids(result), ['d'])
        self.assertTrue(result['exhausted'])

    def test_insertions_between_pages_follow_keyset_not_cross_page_snapshot(self):
        self.native('b'); self.native('d')
        first = self.inventory(limit=1)
        self.native('a'); self.native('c')
        second = self.inventory(cursor=first['next_cursor'])
        self.assertEqual(self.ids(first) + self.ids(second), ['b', 'c', 'd'])
        self.assertEqual(self.ids(self.inventory()), ['a', 'b', 'c', 'd'])
        self.native('z')
        self.assertTrue(second['exhausted'])  # That snapshot, not future completeness.
        self.assertEqual(self.ids(self.inventory()), ['a', 'b', 'c', 'd', 'z'])

    def test_supersession_between_pages_preserves_anchor_and_observed_states(self):
        self.write('a'); self.write('b')
        first = self.inventory(limit=1, state='active')
        self.adapter.call('memory_supersede', {**record('z', 'Replacement.'), 'supersedes': 'a'})
        second = self.inventory(cursor=first['next_cursor'], state='active')
        self.assertEqual(self.ids(first), ['a'])
        self.assertEqual(self.ids(second), ['b', 'z'])
        self.assertEqual(first['records'][0]['state'], 'active')
        self.assertEqual(self.inspect('a')['record']['state'], 'superseded')

    def test_exact_inspection_provenance_original_text_and_one_hop_lineage(self):
        old = self.write('old', 'Original négation: do not delete.')['record']
        self.adapter.call('memory_supersede', {**record('new', 'Replacement.'), 'supersedes': 'old'})
        self.adapter.call('memory_supersede', {**record('latest', 'Final.'), 'supersedes': 'new'})
        result = self.inspect('old'); item = result['record']
        self.assertEqual(result['inspection_role'], 'historical_inspection')
        for key in ('text', 'sources', 'provenance', 'project_id'):
            self.assertEqual(item[key], old[key])
        self.assertEqual(item['superseded_by'], 'new')
        self.assertNotIn('latest', encoded(result).decode())
        self.assertEqual(item['source_labels'], [{'event_id': old['sources'][0]['event_id'],
                                                'source_ref': old['provenance']['source_ref']}])
        self.assert_unverified(result, 'record')
        self.assertEqual(self.inspect('latest')['record']['supersedes'], 'new')

    def test_native_multiple_source_labels_are_opaque_and_bounded(self):
        labels = ['synthetic:界', 'https://example.invalid/do-not-fetch']
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'sources')
            events = store.append_events(self.adapter.project, 'sources', [
                EventInput(str(i), 'note', 'source payload excluded', source_ref=label)
                for i, label in enumerate(labels)]).events
            store.put_records(self.adapter.project, [RecordInput('native', 'fact', 'Stored assertion.',
                tuple(SourceRef(e.event_id) for e in events))])
        result = self.inspect('native')
        self.assertEqual({x['event_id']: x['source_ref'] for x in result['record']['source_labels']},
                         {e.event_id: e.source_ref for e in events})
        self.assertNotIn('source payload excluded', encoded(result).decode())
        self.assertIsNone(result['record']['provenance']['source_ref'])

    def test_native_identifier_boundary_is_discoverable_and_inspectable(self):
        rid = 'x' * 128; self.native(rid)
        self.assertEqual(self.ids(self.inventory()), [rid])
        self.assertEqual(self.inspect(rid)['record']['record_id'], rid)
        for invalid in ('', 'x' * 129, '../x', 'é', None, True, 5):
            with self.subTest(rid=invalid), self.assertRaises(InvalidInput): self.inspect(invalid)

    def test_null_match_mismatch_provisional_do_not_claim_revision_or_truth(self):
        head = self.adapter.fingerprint()
        for rid, fp, state in [('null', None, 'active'), ('match', head, 'active'),
                                ('mismatch', 'other', 'active'), ('proposal', None, 'provisional')]:
            self.native(rid, fp, state)
        before = self.adapter.call('memory_search', {'query': 'maintenance'})
        with patch.object(self.adapter, 'fingerprint', side_effect=AssertionError('No HEAD read authorized')):
            self.assert_unverified(self.inventory(), 'inventory')
            for rid in ('null', 'match', 'mismatch', 'proposal'):
                self.assert_unverified(self.inspect(rid), 'record')
        self.assertEqual(before, self.adapter.call('memory_search', {'query': 'maintenance'}))
        self.assertEqual({r['record_id'] for r in before['active_context']['records']}, {'null', 'match'})

    def test_exact_utf8_total_response_budgets_include_scope(self):
        self.native('one', '界' * 80, wording='é界' * 1000)
        for call in (lambda **a: self.inventory(**a), lambda **a: self.inspect('one', **a)):
            result = call(); size = len(encoded(result))
            self.assertGreater(size, 1024)
            self.assertEqual(result, call(byte_budget=size))
            with self.assertRaises(BudgetExceeded): call(byte_budget=size - 1)
            without_scope = len(encoded({k: v for k, v in result.items() if k != 'verification_scope'}))
            self.assertLess(without_scope, size)
            with patch('episodic_memory_codex.MAX_RESPONSE', size - 1):
                with self.assertRaises(BudgetExceeded): call()

    def test_actual_total_ceiling_rejects_large_native_provenance_without_truncation(self):
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'large')
            events = store.append_events(self.adapter.project, 'large', [
                EventInput(str(i), 'note', '.', source_ref='界' * 341) for i in range(100)]).events
            store.put_records(self.adapter.project, [RecordInput('large', 'fact', 'x' * 65536,
                tuple(SourceRef(e.event_id) for e in events))])
        before = self.dump()
        with self.assertRaises(BudgetExceeded): self.inspect('large')
        self.assertEqual(self.ids(self.inventory()), ['large'])
        self.assertEqual(before, self.dump())

    def test_sensitive_content_and_metadata_remain_guarded(self):
        self.native('body', wording='api_key=synthetic-sensitive-value')
        self.native('metadata', fingerprint='api_key=synthetic-sensitive-value')
        with self.assertRaises(InvalidInput): self.inspect('body')
        with self.assertRaises(InvalidInput): self.inventory()
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'label')
            e = store.append_events(self.adapter.project, 'label', [EventInput('e', 'note', '.',
                source_ref='password=synthetic-sensitive-value')]).events[0]
            store.put_records(self.adapter.project, [RecordInput('label', 'note', 'Harmless.', (SourceRef(e.event_id),))])
        with self.assertRaises(InvalidInput): self.inspect('label')

    def test_complete_workflow_leaves_database_config_and_search_unchanged(self):
        self.write('a'); self.write('b')
        self.adapter.call('memory_supersede', {**record('c', 'Maintenance revised.'), 'supersedes': 'a'})
        self.write('pending')
        config = self.root / '.codex'; config.mkdir(); config = config / 'config.toml'
        config.write_bytes(b'# synthetic preserved configuration\n')
        freshness.FreshnessScope.save(self)
        before = self.dump(); config_bytes = config.read_bytes()
        search = self.adapter.call('memory_search', {'query': 'maintenance'})
        empty = self.adapter.call('memory_search', {'query': ''})
        page = self.inventory(limit=1); self.inspect(self.ids(page)[0])
        while page['next_cursor']:
            page = self.inventory(limit=1, cursor=page['next_cursor'])
            self.inspect(self.ids(page)[0])
        self.assertEqual(before, self.dump())
        self.assertEqual(config_bytes, config.read_bytes())
        self.assertEqual(search, self.adapter.call('memory_search', {'query': 'maintenance'}))
        self.assertEqual(empty, self.adapter.call('memory_search', {'query': ''}))
        self.assertEqual(empty['active_context']['records'], [])

    def test_stdio_discovery_schema_errors_recovery_and_fresh_process_cursor(self):
        self.write('a'); self.write('b')
        before = self.dump(); client = Client(self.root)
        try:
            registered = {t['name']: t for t in client.rpc('tools/list', {})['result']['tools']}
            self.assertEqual(set(registered), {t['name'] for t in TOOLS})
            for name in ('memory_inventory', 'memory_inspect'):
                self.assertTrue(registered[name]['annotations']['readOnlyHint'])
                self.assertFalse(registered[name]['inputSchema']['additionalProperties'])
            self.assertEqual(registered['memory_inspect']['inputSchema']['required'], ['record_id'])
            for name, args in [('memory_inventory', {'limit': True}), ('memory_inventory', {'bad': 1}),
                               ('memory_inspect', {}), ('memory_inspect', {'record_id': 'private-missing'})]:
                error = client.rpc('tools/call', {'name': name, 'arguments': args})['result']
                self.assertTrue(error['isError'])
                self.assertNotIn('private-missing', str(error))
            page = client.call('memory_inventory', {'limit': 1})
            self.assertEqual(self.ids(page), ['a'])
        finally: client.close()
        restarted = Client(self.root)
        try:
            result = restarted.call('memory_inventory', {'cursor': page['next_cursor']})
            self.assertEqual(self.ids(result), ['b'])
            self.assertTrue(result['exhausted'])
            self.assert_unverified(restarted.call('memory_inspect', {'record_id': 'b'}), 'record')
        finally: restarted.close()
        self.assertEqual(before, self.dump())

    def test_read_view_rejects_writes_and_missing_database_creation(self):
        # Internal inspection connection must be enforced read-only, not just labelled.
        with self.adapter.open(readonly=True) as store:
            self.assertEqual(store._connection.execute('PRAGMA query_only').fetchone(), (1,))
            with self.assertRaises(sqlite3.OperationalError):
                store._connection.execute("DELETE FROM records")
            store._connection.execute('PRAGMA query_only=OFF')
            with self.assertRaises(sqlite3.OperationalError):
                store._connection.execute("DELETE FROM records")  # URI mode=ro is independent.
        missing = self.root / 'missing'; missing.mkdir()
        other = Adapter(missing)
        with self.assertRaises(StorageFailure): other.call('memory_inventory', {})
        self.assertFalse(other.path.exists())

    def test_schema_one_is_not_upgraded_by_inventory_or_inspection(self):
        other = self.root / 'old'; other.mkdir(); a = Adapter(other)
        a.path.parent.mkdir(parents=True)
        with Store(a.path) as store: store.create_project(a.project, 'synthetic:old')
        before = a.path.read_bytes()
        for name, args in [('memory_inventory', {}), ('memory_inspect', {'record_id': 'a'})]:
            with self.assertRaises(SchemaIncompatible): a.call(name, args)
        self.assertEqual(before, a.path.read_bytes())

    def test_sql_work_budget_fails_closed(self):
        from episodic_memory_codex import inspection
        before = self.dump()
        with patch.object(inspection, 'MAX_SQL_STEPS', 0):
            with self.assertRaises(BudgetExceeded): self.inventory()
        with patch.object(inspection, 'MAX_SQL_STEPS', 1), patch.object(inspection, 'PROGRESS_INTERVAL', 1):
            with self.assertRaises(BudgetExceeded): self.inspect('absent')
        with self.assertRaises(BudgetExceeded):
            with self.adapter.open(readonly=True) as store:
                # Exercise interruption after initialization, not only open admission.
                store._steps = inspection.MAX_SQL_STEPS
                store.inventory(self.adapter.project)
                store._connection.execute('WITH RECURSIVE n(x) AS '
                    '(VALUES(0) UNION ALL SELECT x+1 FROM n WHERE x<10000) SELECT sum(x) FROM n').fetchone()
        self.assertEqual(before, self.dump())

    def test_inventory_query_plan_uses_existing_project_id_record_id_index(self):
        self.native('a'); self.native('b')
        with self.adapter.open(readonly=True) as store:
            plans = store._connection.execute('EXPLAIN QUERY PLAN SELECT record_id, kind, polarity, state, '
                'repository_fingerprint FROM records WHERE project_id=? AND record_id>? '
                'ORDER BY record_id COLLATE BINARY LIMIT ?', (self.adapter.project, 'a', 51)).fetchall()
        detail = ' '.join(p[3] for p in plans)
        self.assertIn('SEARCH records USING INDEX sqlite_autoindex_records_1', detail)
        self.assertNotIn('TEMP B-TREE', detail)
