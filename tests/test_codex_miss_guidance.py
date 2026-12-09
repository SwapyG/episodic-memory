"""Synthetic search-miss workflow; no original project data or model calls."""
import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
from unittest.mock import patch

from episodic_memory import BudgetExceeded, EventInput, InvalidInput, RecordInput, SourceRef, StorageFailure
from episodic_memory_codex import Adapter, ContextAssembler, encoded
from test_codex_adapter import Client, record, ROOT


class MissGuidanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='.miss-test-', dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.adapter = Adapter(self.root)
        self.adapter.setup()
        self.adapter.call('memory_record', record('a-old', 'Old snapshot policy.'))
        self.adapter.call('memory_supersede',
                          {**record('b-current', 'Current snapshot policy.'),
                           'supersedes': 'a-old'})
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'extra')
            event = store.append_events(self.adapter.project, 'extra', [
                EventInput('provisional-event', 'instruction', 'provisional marker')
            ]).events[0]
            store.put_records(self.adapter.project, [
                RecordInput('c-provisional', 'requirement', event.payload,
                            (SourceRef(event.event_id),), state='provisional')
            ])
            store.create_project('foreign', 'synthetic:foreign')
            store.create_episode('foreign', 'other')
            event = store.append_events('foreign', 'other', [
                EventInput('foreign-event', 'instruction', 'foreignsecret marker')
            ]).events[0]
            store.put_records('foreign', [
                RecordInput('foreign-id', 'requirement', event.payload,
                            (SourceRef(event.event_id),))
            ])

    def search(self, query, **kw):
        return self.adapter.call('memory_search', {'query': query, **kw})

    def ids(self, query):
        return [r['record_id'] for r in self.search(query)['active_context']['records']]

    def dump(self):
        with sqlite3.connect(self.adapter.path.as_uri() + '?mode=ro', uri=True) as db:
            return '\n'.join(db.iterdump())

    def test_baseline_literal_contract_and_isolation(self):
        expected = {'snapshot': ['b-current'], 'snapshots': [],
                    'snapshot policy': ['b-current'], 'snapshot unrelated': [],
                    'neverpresent': [], 'foreignsecret': [],
                    'provisional': [], 'Old': []}
        actual = {query: self.ids(query) for query in expected}
        self.assertEqual(actual, expected)
        print('Synthetic literal reproduction:', json.dumps(actual, sort_keys=True))

    def test_opt_in_only_empty_and_no_implicit_calls(self):
        before = self.dump()
        default = self.search('snapshots')
        self.assertNotIn('miss_guidance', default)
        with patch.object(Adapter, 'call', wraps=self.adapter.call) as calls:
            guided = self.search('snapshots', miss_guidance=True)
            self.assertEqual(calls.call_count, 1)
        self.assertEqual({k: v for k, v in guided.items() if k != 'miss_guidance'}, default)
        notice = guided['miss_guidance']
        self.assertIn('does not establish', notice)
        self.assertIn('memory_inventory', notice)
        self.assertIn('memory_inspect', notice)
        self.assertIn('source', notice)
        self.assertNotIn('snapshots', notice)
        self.assertEqual(self.search('snapshot', miss_guidance=True), self.search('snapshot'))
        self.assertEqual(self.search('neverpresent', miss_guidance=True)['active_context']['records'], [])
        self.assertEqual(before, self.dump())

    def test_invalid_options_and_errors_remain_errors(self):
        for bad in ('true', 1, None, [], {}):
            with self.subTest(bad=bad), self.assertRaises(InvalidInput):
                self.search('snapshot', miss_guidance=bad)
        with self.assertRaises(BudgetExceeded):
            self.search('x' * 1025, miss_guidance=True)
        with patch.object(ContextAssembler, 'assemble_context', side_effect=StorageFailure('synthetic')):
            with self.assertRaises(StorageFailure):
                self.search('snapshot', miss_guidance=True)

    def test_budget_omission_and_outer_response_bound(self):
        self.adapter.call('memory_record', record('large', 'needle ' + 'z' * 2500))
        ordinary = self.search('needle', byte_budget=512)
        self.assertEqual(ordinary['active_context']['records'], [])
        self.assertEqual(ordinary['active_context']['omissions'][0]['record_id'], 'large')
        guided = self.search('needle', byte_budget=512, miss_guidance=True)
        self.assertIn('budget omissions', guided['miss_guidance'])
        self.assertEqual(guided['active_context'], ordinary['active_context'])
        with patch('episodic_memory_codex.MAX_RESPONSE', len(encoded(ordinary))):
            self.assertEqual(self.search('needle', byte_budget=512), ordinary)
            with self.assertRaises(BudgetExceeded):
                self.search('needle', byte_budget=512, miss_guidance=True)

    def test_mcp_workflow_pagination_and_source_review(self):
        source = self.root / 'approved-source.txt'
        source.write_text('Current snapshot policy.', encoding='utf-8')
        client = Client(self.root)
        try:
            tools = client.rpc('tools/list', {})['result']['tools']
            self.assertEqual(len(tools), 7)
            initial = client.call('memory_search', {'query': 'snapshot policy'})
            self.assertEqual(initial['active_context']['records'][0]['record_id'], 'b-current')
            miss = client.call('memory_search', {'query': 'snapshots', 'miss_guidance': True})
            self.assertEqual(miss['active_context']['records'], [])
            self.assertIn('source', miss['miss_guidance'])
            recovered = client.call('memory_search', {'query': 'snapshot'})
            self.assertEqual(recovered['active_context']['records'][0]['record_id'], 'b-current')
            page = client.call('memory_inventory', {'state': 'active', 'limit': 1})
            self.assertEqual(page['records'], [])
            self.assertIsNotNone(page['next_cursor'])
            page = client.call('memory_inventory', {'state': 'active', 'limit': 1,
                                                       'cursor': page['next_cursor']})
            self.assertEqual(page['records'][0]['record_id'], 'b-current')
            item = client.call('memory_inspect', {'record_id': 'b-current'})
            self.assertEqual(item['record']['state'], 'active')
            self.assertEqual(item['record']['text'], source.read_text(encoding='utf-8'))
            self.assertIn('sources', item['record'])
            old = client.call('memory_inspect', {'record_id': 'a-old'})
            self.assertEqual(old['record']['state'], 'superseded')
            provisional = client.call('memory_inspect', {'record_id': 'c-provisional'})
            self.assertEqual(provisional['record']['state'], 'provisional')
            absent = client.rpc('tools/call', {'name': 'memory_inspect',
                                               'arguments': {'record_id': 'missing'}})['result']
            self.assertTrue(absent['isError'])
            self.assertLessEqual(len(encoded(miss)), 131072)
        finally:
            client.close()
