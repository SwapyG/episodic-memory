import ast
import csv
from copy import deepcopy
from dataclasses import FrozenInstanceError, replace
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from episodic_memory import CheckpointStore
from episodic_bench import ArtifactError, ConfigurationError, ManifestError
from episodic_bench.common import digest, encode
from episodic_bench.fixtures import generate
from episodic_bench.manifest import validate
from episodic_bench.metrics import aggregate, ratio, score
from episodic_bench.policies import Outcome, VisibleCase, execute, prepare
from episodic_bench.runner import Configuration, destination, export, load, rescore, run, source_map, verify_freeze, write_new

BASELINE = 'aec94d6cce490d4372a6b9f1bffbcf97be17a3bf'


def rehash(manifest):
    for case in manifest['cases']:
        case['hash'] = digest({k:v for k,v in case.items() if k != 'hash'})
    manifest['hash'] = digest({k:v for k,v in manifest.items() if k != 'hash'})
    return manifest


class BenchTest(unittest.TestCase):
    def setUp(self):
        self.manifest = generate()
        self.directory = tempfile.TemporaryDirectory(prefix='.p2a-test-',dir=Path.cwd())
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def case(self, name='negation-8'):
        return deepcopy(next(c for c in self.manifest['cases'] if c['id'] == name))

    def prediction(self, case=None, baseline='B2'):
        case = self.case() if case is None else case
        path = self.root / f'fixture{len(list(self.root.glob("*.db")))}.db'
        visible = VisibleCase(encode(case['visible']))
        sources = prepare(path,visible)
        with CheckpointStore(path) as store:
            return execute(store,visible,baseline), sources


class E01Manifest(BenchTest):
    def test_generation_frozen_hashes_seed_and_splits(self):
        self.assertEqual(encode(self.manifest), encode(generate()))
        validate(self.manifest)
        verify_freeze(self.manifest)
        self.assertEqual(len(self.manifest['cases']),32)
        self.assertEqual({s:sum(c['split']==s for c in self.manifest['cases']) for s in ('train','dev','test')},
                         {'train':6,'dev':8,'test':18})
        self.assertEqual(len({c['family'] for c in self.manifest['cases']}),16)
        self.assertEqual({len(c['visible']['events']) for c in self.manifest['cases']} & {9,81}, {9,81})

    def test_hash_tampering_oracle_source_disagreement_and_missing_truth(self):
        changed = deepcopy(self.manifest)
        changed['cases'][0]['visible']['events'][0]['payload'] = 'altered source'
        with self.assertRaises(ManifestError): validate(changed)
        with self.assertRaises(ManifestError): validate(rehash(changed))
        changed = deepcopy(self.manifest)
        changed['cases'][0]['oracle']['expected'] = []
        with self.assertRaises(ManifestError): validate(rehash(changed))
        changed = deepcopy(self.manifest)
        changed['cases'][0]['oracle']['unavailable'] = ['m000']
        with self.assertRaises(ManifestError): validate(rehash(changed))

    def test_split_template_and_near_duplicate_contamination_rejected(self):
        changed = deepcopy(self.manifest)
        changed['cases'][1]['split'] = 'test'
        with self.assertRaises(ManifestError): validate(rehash(changed))
        changed = deepcopy(self.manifest)
        clone = deepcopy(changed['cases'][0])
        clone.update(id='copy-1',family='new-family',template='new-template',split='test')
        changed['cases'].append(clone)
        with self.assertRaises(ManifestError): validate(rehash(changed))

    def test_visibility_schema_rejects_oracle_fields_and_bad_limits(self):
        for field,value in [('required',['m000']),('budget',True),('budget',0),('budget',131073),('query','x'*1025)]:
            changed = deepcopy(self.manifest)
            changed['cases'][0]['visible'][field] = value
            with self.subTest(field=field,value=type(value)), self.assertRaises(ManifestError):
                validate(rehash(changed))

    def test_locked_protocol_rejects_rehashed_dataset_and_file_changes(self):
        changed = deepcopy(self.manifest)
        changed['cases'][0]['seed'] += 1
        validate(rehash(changed))
        with self.assertRaises(ArtifactError): verify_freeze(changed)
        protocol = load('benchmarks/protocol.json')
        protocol['files']['src/episodic_bench/policies.py'] = '0'*64
        protocol['hash'] = digest({k:v for k,v in protocol.items() if k != 'hash'})
        with patch('episodic_bench.runner.load',return_value=protocol), self.assertRaises(ArtifactError):
            verify_freeze(self.manifest)


class E02Policies(BenchTest):
    def test_common_eligibility_and_foreign_same_id(self):
        case=self.case('revision-8'); case['visible']['budget']=131072
        foreign=deepcopy(case['visible']['events'][0]); foreign.update(id='foreign-event',project='beta',payload='binary foreign material')
        case['visible']['events'].append(foreign)
        for baseline in ('B0','B1','B2','B3'):
            prediction,_=self.prediction(case,baseline)
            records=json.loads(prediction.payload)['records']
            self.assertNotIn('old-rev',[r['record_id'] for r in records])
            self.assertNotIn('proposal',[r['record_id'] for r in records])
            self.assertTrue(all(r['text']!='binary foreign material' for r in records))

    def test_independent_full_recent_fts_and_existing_assembler(self):
        case = self.case()
        case['visible']['budget'] = 1500
        predictions = {b:self.prediction(case,b)[0] for b in ('B0','B1','B2','B3')}
        self.assertEqual(predictions['B0'].status,'overflow')
        self.assertIsNone(predictions['B0'].payload)
        recent = json.loads(predictions['B1'].payload)['records']
        self.assertEqual(recent[0]['record_id'],'d007')
        self.assertNotIn('m000',[r['record_id'] for r in recent])
        for b in ('B2','B3'):
            self.assertEqual([r['record_id'] for r in json.loads(predictions[b].payload)['records']],['m000'])
        self.assertTrue(all(p.payload is None or len(p.payload)<=1500 for p in predictions.values()))

    def test_full_history_exact_boundary_and_unicode_whole_records(self):
        case = self.case('unicode-8'); case['visible']['budget']=131072
        complete,_ = self.prediction(case,'B0')
        size = len(complete.payload)
        case['visible']['budget']=size
        exact,_ = self.prediction(case,'B0')
        # UUIDs depend on visible input, but have fixed length and identical wording.
        self.assertEqual(len(exact.payload),size)
        self.assertEqual(json.loads(exact.payload)['records'][0]['text'],case['oracle']['expected'][0]['text'])
        case['visible']['budget']=size-1
        overflow,_ = self.prediction(case,'B0')
        self.assertEqual((overflow.status,overflow.required_bytes,overflow.payload),('overflow',size,None))

    def test_mandatory_overflow_and_inapplicable_baselines(self):
        case = self.case('overflow-8')
        for baseline in ('B0','B1','B2'):
            prediction,_ = self.prediction(case,baseline)
            self.assertEqual(prediction.status,'inapplicable')
        prediction,sources = self.prediction(case,'B3')
        result = score(case,prediction,sources,stable=True,recovery=None)
        self.assertEqual(result['metrics']['mandatory_overflow_correctness']['value'],1)
        self.assertFalse(result['fidelity_success'])
        wrong = score(case,replace(prediction,required_bytes=prediction.required_bytes+1),sources,stable=True,recovery=None)
        self.assertEqual(wrong['metrics']['mandatory_overflow_correctness']['value'],0)

    def test_candidate_cap_and_literal_empty_queries(self):
        case=self.case('negation-80'); case['visible']['query']='documentation'; case['visible']['budget']=131072
        for baseline in ('B2','B3'):
            prediction,_=self.prediction(case,baseline)
            self.assertEqual((prediction.eligible_matches,prediction.candidates),(80,50))
            self.assertEqual(len(json.loads(prediction.payload)['records']),50)
        for query in ('', '"; DROP TABLE records; --'):
            case['visible']['query']=query
            prediction,_=self.prediction(case,'B2')
            self.assertEqual(json.loads(prediction.payload)['records'],[])

    def test_oracle_not_supplied_to_policies_and_stable_fixture_ids(self):
        case=self.case(); first,sources=self.prediction(case)
        case['oracle']['required']=[]; case['oracle']['expected']=[]; case['labels']=['not-visible']
        second,sources2=self.prediction(case)
        self.assertEqual((first,sources),(second,sources2))
        self.assertEqual(sources,source_map(case['visible']))
        tree=ast.parse(Path('src/episodic_bench/policies.py').read_text())
        imports=[node.module for node in ast.walk(tree) if isinstance(node,ast.ImportFrom)]
        self.assertTrue(set(imports).isdisjoint({'metrics','manifest','fixtures'}))


class E03Scoring(BenchTest):
    def test_complete_conflict_pair_and_exact_numeric_revision(self):
        case=self.case(); extra=deepcopy(case['visible']['events'][0])
        extra.update(id='second',payload='telemetry is required at 42 ms.')
        extra['record'].update(id='m001',polarity='affirmed')
        case['visible']['events'].append(extra)
        case['oracle'].update(required=['m000','m001'],constraints=['m000','m001'],relevant=['m000','m001'],
                             expected=case['oracle']['expected']+[{'id':'m001','text':extra['payload']}],conflicts=[['m000','m001']])
        prediction,sources=self.prediction(case)
        result=score(case,prediction,sources,stable=True,recovery=None)
        self.assertTrue(result['fidelity_success'])
        self.assertEqual(result['metrics']['contradiction_coverage']['value'],1)
        data=json.loads(prediction.payload)
        next(r for r in data['records'] if r['record_id']=='m001')['text']='telemetry is required at 24 ms.'
        bad=score(case,replace(prediction,payload=encode(data)),sources,stable=True,recovery=None)
        self.assertEqual(bad['metrics']['contradiction_coverage']['value'],0)
        self.assertEqual(bad['metrics']['required_recall']['value'],.5)

    def test_malformed_envelope_never_earns_fidelity(self):
        case=self.case(); prediction,sources=self.prediction(case)
        for value in (b'[]',b'null',b'not JSON',b'{"records":false}'):
            result=score(case,replace(prediction,payload=value),sources,stable=True,recovery=None)
            self.assertFalse(result['fidelity_success'])
            self.assertEqual(result['metrics']['fidelity_error_rate']['value'],1)

    def test_exact_negation_and_scorer_mutations(self):
        case=self.case(); prediction,sources=self.prediction(case)
        result=score(case,prediction,sources,stable=True,recovery=None)
        self.assertTrue(result['fidelity_success'])
        self.assertEqual(result['metrics']['required_recall'],ratio(1,1))
        for field,value in [('text','Enable telemetry.'),('polarity','affirmed'),('record_id','invented'),('state','provisional')]:
            data=json.loads(prediction.payload); data['records'][0][field]=value
            bad=score(case,replace(prediction,payload=encode(data)),sources,stable=True,recovery=None)
            self.assertFalse(bad['fidelity_success'])
            self.assertEqual(bad['metrics']['required_recall']['numerator'],0)
        data=json.loads(prediction.payload); data['records'].append(data['records'][0])
        self.assertFalse(score(case,replace(prediction,payload=encode(data)),sources,stable=True,recovery=None)['fidelity_success'])

    def test_stale_superseded_and_project_contamination_mutations(self):
        case=self.case(); prediction,sources=self.prediction(case)
        stale=deepcopy(case); stale['visible']['events'][0]['record']['fingerprint']='old'
        self.assertEqual(score(stale,prediction,sources,stable=True,recovery=None)['metrics']['stale_current_rate']['value'],1)
        superseded=deepcopy(case); new=deepcopy(superseded['visible']['events'][0]); new['id']='revision'
        new['record'].update(id='m001',supersedes='m000'); superseded['visible']['events'].append(new)
        self.assertEqual(score(superseded,prediction,sources | {'revision':'synthetic-revision-source'},stable=True,recovery=None)['metrics']['superseded_current_rate']['value'],1)
        foreign=json.loads(prediction.payload); foreign['project_id']='beta'
        bad=score(case,replace(prediction,payload=encode(foreign)),sources,stable=True,recovery=None)
        self.assertEqual(bad['metrics']['project_violation_rate']['value'],1)
        self.assertEqual(bad['metrics']['required_recall']['value'],0)

    def test_missing_evidence_zero_denominators_and_conflict_pair(self):
        case=self.case(); prediction,sources=self.prediction(case)
        missing=deepcopy(case); missing['oracle'].update(required=['absent'],constraints=[],relevant=['absent'],expected=[{'id':'absent','text':'unobserved'}])
        result=score(missing,prediction,sources,stable=True,recovery=None)
        self.assertEqual(result['metrics']['required_recall']['value'],0)
        self.assertIsNone(result['metrics']['constraint_coverage']['value'])
        empty=json.loads(prediction.payload); empty['records']=[]
        result=score(case,replace(prediction,payload=encode(empty)),sources,stable=True,recovery=None)
        self.assertIsNone(result['metrics']['irrelevant_rate']['value'])
        case['oracle']['conflicts']=[['m000','absent']]
        self.assertEqual(score(case,prediction,sources,stable=True,recovery=None)['metrics']['contradiction_coverage']['value'],0)
        case['oracle'].update(required=[],constraints=[],relevant=[],expected=[],conflicts=[])
        result=score(case,replace(prediction,payload=encode(empty)),sources,stable=True,recovery=None)
        self.assertTrue(result['fidelity_success'])
        self.assertIsNone(result['metrics']['required_recall']['value'])

    def test_over_budget_and_instability_are_visible(self):
        case=self.case(); prediction,sources=self.prediction(case)
        case['visible']['budget']=len(prediction.payload)-1
        result=score(case,prediction,sources,stable=False,recovery=None)
        self.assertEqual(result['metrics']['byte_budget_compliance']['value'],0)
        self.assertEqual(result['metrics']['bundle_stability']['value'],0)
        self.assertFalse(result['fidelity_success'])

    def test_macro_micro_and_undefined_denominators(self):
        rows=[{'baseline':'B2','score':{'applicable':True,'fidelity_success':True,'metrics':{'required_recall':ratio(n,d)}}}
              for n,d in ((1,1),(2,4),(0,0))]
        result=aggregate(rows)['B2']['metrics']['required_recall']
        self.assertEqual(result['macro'],.75)
        self.assertEqual(result['micro']['value'],.6)
        self.assertEqual((result['defined_tasks'],result['applicable_tasks']),(2,3))


class E04Runner(BenchTest):
    def test_output_path_traversal_symlinks_and_unhashable_config_fail_typed(self):
        with self.assertRaises(ArtifactError):
            destination(Path.cwd()/'..'/'not-allowed.json')
        shortcut=self.root/'shortcut'; shortcut.symlink_to(self.root,target_is_directory=True)
        with self.assertRaises(ArtifactError):
            destination(shortcut/'result.json')
        with self.assertRaises(ConfigurationError):
            Configuration(('negation-8',),baselines=(['B0'],)).validate(self.manifest)

    def test_rehashed_wrong_scores_and_provenance_are_rejected(self):
        result,_=run(self.manifest,Configuration(('negation-8',),baselines=('B2',)))
        for change in ('score','family','version','duplicate','bytes'):
            bad=deepcopy(result)
            if change=='score': bad['rows'][0]['score']['metrics']['required_recall']['value']=.25
            elif change=='family': bad['rows'][0]['family']='other'
            elif change=='version': bad['version']='future'
            elif change=='duplicate': bad['rows'].append(deepcopy(bad['rows'][0]))
            else: bad['rows'][0]['serialized_bytes']+=1
            bad['hash']=digest({k:v for k,v in bad.items() if k!='hash'})
            with self.subTest(change=change),self.assertRaises(ArtifactError):
                rescore(self.manifest,bad)

    def test_invalid_configuration_and_heldout_guard_before_execution(self):
        for config in (Configuration(('decision-8',),split='test'),Configuration(('missing',)),
                       Configuration(('negation-8',),repetitions=True),Configuration(('negation-8',),seed=1),
                       Configuration(('negation-8',),baselines=('B9',)),Configuration(('negation-8',)*5)):
            with patch('episodic_bench.runner.prepare') as prepare_mock, self.assertRaises(ConfigurationError):
                run(self.manifest,config)
            prepare_mock.assert_not_called()
        with self.assertRaises(FrozenInstanceError):
            Configuration(('negation-8',)).seed=2

    def test_repeated_run_reproducibility_and_rescore(self):
        config=Configuration(('negation-8',),baselines=('B2','B3'))
        first,timings=run(self.manifest,config)
        second,other=run(self.manifest,config)
        self.assertEqual(encode(first),encode(second))
        self.assertEqual(rescore(self.manifest,first),first['summary'])
        self.assertEqual(len(timings['samples']),4)
        self.assertTrue(all(row['latency_ns']>=0 for row in timings['samples']))
        self.assertEqual(timings['result_hash'],first['hash'])
        self.assertEqual(first['agent_task_success'],'NOT_MEASURED')

    def test_recovery_in_fresh_process_exact_oracle(self):
        result,_=run(self.manifest,Configuration(('recovery-8',),baselines=('B3',)))
        self.assertEqual(result['rows'][0]['score']['metrics']['recovery_correctness']['value'],1)
        wrong=deepcopy(result); wrong['rows'][0]['recovery']['generation']=2
        wrong['hash']=digest({k:v for k,v in wrong.items() if k!='hash'})
        with self.assertRaises(ArtifactError): rescore(self.manifest,wrong)

    def test_artifacts_csv_completion_no_overwrite_and_tampering(self):
        result,observations=run(self.manifest,Configuration(('overflow-8',)))
        folder=self.root/'result'; export(folder,result,observations)
        self.assertEqual(load(folder/'results.json')['hash'],result['hash'])
        completion=load(folder/'complete.json')
        for name,expected in completion['files'].items():
            self.assertEqual(sha256((folder/name).read_bytes()).hexdigest(),expected)
        self.assertIn('mandatory_overflow_correctness',(folder/'metrics.csv').read_text())
        with (folder/'metrics.csv').open(newline='') as stream:
            csv_rows=list(csv.DictReader(stream))
        metric=next(r for r in csv_rows if r['baseline']=='B3' and r['metric']=='mandatory_overflow_correctness')
        self.assertEqual((metric['numerator'],metric['denominator'],metric['value']),('1','1','1.0'))
        self.assertEqual(sum(r['metric']=='NA' for r in csv_rows),3)
        self.assertIn('NOT MEASURED',(folder/'SUMMARY.md').read_text())
        before=(folder/'results.json').read_bytes()
        with self.assertRaises(ArtifactError): export(folder,result,observations)
        self.assertEqual((folder/'results.json').read_bytes(),before)
        result['rows'][0]['score']['applicable']=True
        with self.assertRaises(ArtifactError): rescore(self.manifest,result)

    def test_cli_offline_generation_validation_run_and_score_exit_codes(self):
        def cli(*args):
            return subprocess.run([sys.executable,'-m','episodic_bench',*map(str,args)],capture_output=True,text=True,timeout=20)
        manifest=self.root/'manifest.json'; output=self.root/'cli-results'
        for args in [('generate','--out',manifest),('validate','--manifest',manifest),
                     ('run','--manifest',manifest,'--out',output,'--cases','negation-8','--baselines','B2'),
                     ('score','--manifest',manifest,'--results',output/'results.json','--out',self.root/'scores.json')]:
            result=cli(*args); self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(cli('generate','--out',manifest).returncode,5)
        self.assertEqual(cli('run','--manifest',manifest,'--out',self.root/'heldout','--cases','decision-8','--split','test').returncode,4)
        self.assertEqual(cli('unknown').returncode,2)
        (self.root/'bad.json').write_text('{}')
        self.assertEqual(cli('validate','--manifest',self.root/'bad.json').returncode,3)

    def test_all_prior_tests_and_runtime_unchanged(self):
        files=subprocess.check_output(['git','ls-tree','-r','--name-only',BASELINE,'tests','src/episodic_memory'],text=True).splitlines()
        for name in files:
            self.assertEqual(Path(name).read_bytes(),subprocess.check_output(['git','show',BASELINE+':'+name]),name)
        for path in Path('src/episodic_bench').glob('*.py'):
            tree=ast.parse(path.read_text())
            for node in ast.walk(tree):
                if isinstance(node,ast.Import):
                    self.assertTrue({a.name.split('.')[0] for a in node.names}.isdisjoint({'socket','urllib','http','requests'}))
