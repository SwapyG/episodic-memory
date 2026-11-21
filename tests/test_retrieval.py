from dataclasses import replace

from episodic_memory import BudgetExceeded, InvalidInput, RecordConfig, RecordStore, SourceRef
from record_support import RecordTest


class B02Retrieval(RecordTest):
    def test_lexical_terms_ties_and_reopen(self):
        self.store.put_records('alpha', [self.item('z', 'alpha beta'), self.item('a', 'alpha beta'),
                                         self.item('A', 'alpha beta'), self.item('single', 'alpha')])
        found = self.store.retrieve('alpha', 'alpha beta')
        self.assertEqual([m.record.record_id for m in found], ['A','a','z'])
        self.assertEqual(len({m.score for m in found}), 1)
        self.assertEqual(self.store.retrieve('alpha', 'alpha beta'), found)
        self.store.close()
        with RecordStore(self.path) as reopened:
            self.assertEqual(reopened.retrieve('alpha', 'alpha beta'), found)

    def test_ranking_is_bm25_not_id_order(self):
        self.store.put_records('alpha', [self.item('a-long', 'needle '+ 'hay '*100), self.item('z-short', 'needle')])
        found = self.store.retrieve('alpha', 'needle')
        self.assertEqual([m.record.record_id for m in found], ['z-short','a-long'])
        self.assertLess(found[0].score, found[1].score)

    def test_literal_special_characters_and_injection(self):
        self.store.put_records('alpha', [self.item('both', 'alpha OR beta'), self.item('only', 'alpha'),
                                         self.item('sql', 'x DROP TABLE records'), self.item('quote', 'quoted value')])
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha', 'alpha OR beta')], ['both'])
        for query in ('"quoted value"', 'quoted:value*', '(quoted) +value', 'quoted_value'):
            self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha', query)], ['quote'])
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha', "x'; DROP TABLE records; --")], ['sql'])
        for query in ('', '  ', '"*:+(){}[]_-', '\x00'):
            self.assertEqual(self.store.retrieve('alpha', query), ())
        self.store.check_integrity()

    def test_utf8_query_and_result_boundaries(self):
        self.store.put_records('alpha', [self.item(f'row-{i:03}', 'needle é') for i in range(60)])
        for size in (1023, 1024):
            query = 'needle' + ' '*(size-6)
            self.assertEqual(len(self.store.retrieve('alpha', query)), 50)
        self.assertEqual(len(self.store.retrieve('alpha', 'é'+' '*1022)), 50)
        for query in ('x'*1025, 'é'+' '*1023):
            with self.assertRaises(BudgetExceeded):
                self.store.retrieve('alpha', query)
        for query in ('\ud800', b'needle', None):
            with self.assertRaises(InvalidInput):
                self.store.retrieve('alpha', query)
        for limit in (1,49,50):
            self.assertEqual(len(self.store.retrieve('alpha', 'needle', limit=limit)), limit)
        for limit in (0,51,-1,True,1.0,'1'):
            with self.assertRaises(InvalidInput):
                self.store.retrieve('alpha', 'needle', limit=limit)
        with self.assertRaises(InvalidInput):
            self.store.retrieve('alpha', '', include_stale=1)

    def test_many_literal_terms_at_query_limit(self):
        self.store.put_records('alpha', [self.item('x', 'x')])
        query = 'x ' * 512
        self.assertEqual(len(query.encode('utf-8')), 1024)
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha', query)], ['x'])

    def test_config_lower_limits_and_validation(self):
        for name, maximum in (('max_query_bytes',1024), ('max_results',50)):
            for value in (0,maximum+1,True,1.0,'1'):
                with self.assertRaises(InvalidInput):
                    RecordConfig.from_mapping({name:value})
            self.assertEqual(getattr(RecordConfig.from_mapping({name:1}), name), 1)
            self.assertEqual(getattr(RecordConfig.from_mapping({name:maximum}), name), maximum)
        with self.assertRaises(InvalidInput):
            RecordConfig.from_mapping({'unknown':1})
        self.store.put_records('alpha', [self.item('one','x'),self.item('two','x')])
        with RecordStore(self.path, config=RecordConfig(max_query_bytes=1, max_results=1, max_batch_events=1)) as limited:
            self.assertEqual(len(limited.retrieve('alpha','x')),1)
            with self.assertRaises(BudgetExceeded):
                limited.retrieve('alpha','xx')
            with self.assertRaises(InvalidInput):
                limited.retrieve('alpha','x',limit=2)
            with self.assertRaises(BudgetExceeded):
                limited.put_records('alpha',[self.item('three'),self.item('four')])

    def test_project_and_state_filter_before_limit(self):
        foreign = self.foreign()
        self.store.put_records('beta', [replace(self.item(f'b{i}','needle'), sources=(SourceRef(foreign.event_id),)) for i in range(100)])
        self.store.put_records('alpha', [self.item(f's{i}','needle', repository_fingerprint='old') for i in range(60)])
        self.store.put_records('alpha', [self.item('old','needle'), self.item('draft','needle',state='provisional'),
                                         self.item('wanted','needle '+ 'long '*100)])
        self.store.put_records('alpha', [self.item('replacement','other',supersedes='old')])
        found = self.store.retrieve('alpha','needle',current_fingerprint='new',limit=1)
        self.assertEqual([m.record.record_id for m in found], ['wanted'])
        self.assertEqual(len(self.store.retrieve('beta','needle')),50)
        self.assertTrue(all(m.record.project_id == 'beta' for m in self.store.retrieve('beta','needle')))

    def test_cross_episode_and_unknown_project(self):
        from episodic_memory import EventInput
        self.store.create_episode('alpha','later')
        event = self.store.append_events('alpha','later',[EventInput('later','note','needle')]).events[0]
        self.store.put_records('alpha',[self.item('early','needle'),replace(self.item('later','needle'),sources=(SourceRef(event.event_id),))])
        self.assertEqual({m.record.record_id for m in self.store.retrieve('alpha','needle')},{'early','later'})
        with self.assertRaises(InvalidInput):
            self.store.retrieve('missing','')


class B05Eligibility(RecordTest):
    def test_revision_and_unknown_current_fingerprint(self):
        self.store.put_records('alpha',[self.item('durable'),self.item('matching',repository_fingerprint='rev1'),
                                        self.item('stale',repository_fingerprint='rev0')])
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha','telemetry')],['durable'])
        self.assertEqual({m.record.record_id for m in self.store.retrieve('alpha','telemetry',current_fingerprint='rev1')},{'durable','matching'})
        matches = self.store.retrieve('alpha','telemetry',current_fingerprint='rev1',include_stale=True)
        self.assertEqual({m.record.record_id:m.stale for m in matches},{'durable':False,'matching':False,'stale':True})
        matches = self.store.retrieve('alpha','telemetry',include_stale=True)
        self.assertEqual({m.record.record_id:m.stale for m in matches},{'durable':False,'matching':True,'stale':True})
        with self.assertRaises(InvalidInput):
            self.store.retrieve('alpha','telemetry',current_fingerprint='')

    def test_provisional_is_opt_in_and_always_labelled(self):
        self.store.put_records('alpha',[self.item('draft',state='provisional'),self.item('active')])
        self.assertEqual([m.record.record_id for m in self.store.retrieve('alpha','telemetry')],['active'])
        matches=self.store.retrieve('alpha','telemetry',include_provisional=True)
        self.assertEqual({m.record.record_id:m.record.state for m in matches},{'active':'active','draft':'provisional'})
        with self.assertRaises(InvalidInput):
            self.store.retrieve('alpha','telemetry',include_provisional='yes')
