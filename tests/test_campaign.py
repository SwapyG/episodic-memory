"""P2B controls tested with known-wrong outputs and dev-only policy execution."""

from copy import deepcopy
from dataclasses import asdict
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from episodic_bench import ArtifactError, BASELINES, ConfigurationError
from episodic_bench.common import digest, encode
from episodic_bench.fixtures import generate
from episodic_bench.metrics import aggregate, ratio, score
from episodic_bench.policies import Outcome, VisibleCase, prepare, execute
from episodic_bench.runner import ROOT, Configuration, source_map, verify_freeze
from episodic_bench.campaign import (BASELINE, CAMPAIGN_VERSION, CampaignConfiguration, audit, export,
                                      ranked_ids, rescore, run, verify)
from episodic_bench.campaign_analysis import analyze, failures, timing_summary
from episodic_memory import CheckpointStore


def rehash(result):
    result['hash'] = digest({k:v for k,v in result.items() if k!='hash'})
    return result


class F01Campaign(unittest.TestCase):
    def setUp(self):
        self.manifest = generate()
        self.directory = tempfile.TemporaryDirectory(prefix='.p2b-test-',dir=ROOT)
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def artificial_result(self):
        # Intentionally empty/incorrect predictions test verification, not policies.
        lock = audit(self.manifest)
        rows = []
        for c in self.manifest['cases']:
            v = c['visible']
            data = {'format_version':1,'data_role':'untrusted_memory','policy':'current-v1',
                    'project_id':v['project'],'current_fingerprint':v['fingerprint'],'records':[],'omissions':[]}
            for b in BASELINES:
                applicable = b in c['baselines']
                o = Outcome('inapplicable',None) if not applicable else Outcome('ok',encode(data),None,0,0) if b in ('B2','B3') else Outcome('ok',encode(data))
                rows.append({'case':c['id'],'family':c['family'],'split':c['split'],'seed':c['seed'],'baseline':b,
                    'baseline_version':BASELINES[b],'outcome':dict(asdict(o),payload=o.payload.decode() if o.payload else None),
                    'serialized_bytes':len(o.payload) if o.payload else None,'stable':True,'recovery':None,
                    'score':score(c,o,source_map(v),stable=True,recovery=None)})
        result = {'version':CAMPAIGN_VERSION,'campaign_hash':lock['hash'],'protocol_hash':lock['parent_protocol_hash'],
            'dataset_hash':self.manifest['hash'],'configuration':asdict(CampaignConfiguration(tuple(lock['case_ids']))),
            'environment':{'synthetic_unit_test':True},'diagnostics':{c['id']:[] for c in self.manifest['cases']},
            'rows':rows,'summary':aggregate(rows),'agent_task_success':'NOT_MEASURED'}
        rehash(result)
        observations = {'result_hash':result['hash'],'cache':'post-ingestion, first and repeated calls; OS cache uncontrolled',
            'samples':[{'case':r['case'],'baseline':r['baseline'],'repetition':i,'latency_ns':i+1} for r in rows for i in range(2)]}
        return result, observations

    def test_parent_files_and_all_159_prior_tests_unchanged(self):
        verify_freeze(self.manifest)
        files = subprocess.check_output(['git','ls-tree','-r','--name-only',BASELINE,'tests','src/episodic_memory','src/episodic_bench'],text=True).splitlines()
        for name in files:
            self.assertEqual((ROOT/name).read_bytes(),subprocess.check_output(['git','show',BASELINE+':'+name]),name)

    def test_registration_counts_splits_families_and_original_guard(self):
        lock = audit(self.manifest)
        self.assertEqual(len(lock['case_ids']),32)
        self.assertEqual(len({c['family'] for c in self.manifest['cases'] if c['split']=='test'}),9)
        for split in ('train','dev','test'):
            with self.assertRaises(ConfigurationError):
                Configuration(tuple(lock['case_ids']),split=split).validate(self.manifest)

    def test_changed_campaign_registration_rejected_before_policy_execution(self):
        original = audit(self.manifest)
        for field,value in [('case_ids',original['case_ids'][:-1]),('seed',True),('repetitions',3),('parent_protocol_hash','x'),('files',{})]:
            bad = deepcopy(original); bad[field]=value; rehash(bad)
            with patch('episodic_bench.campaign.load',return_value=bad), patch('episodic_bench.campaign.prepare') as prep:
                with self.assertRaises(ArtifactError): run(self.manifest)
                prep.assert_not_called()
        bad = deepcopy(original); bad['files']['docs/P2B_CAMPAIGN.md']='0'*64; rehash(bad)
        with patch('episodic_bench.campaign.load',return_value=bad),self.assertRaises(ArtifactError): audit(self.manifest)

    def test_independent_rescore_never_executes_policies(self):
        result,_ = self.artificial_result()
        with patch('episodic_bench.campaign.execute',side_effect=AssertionError('must not execute')):
            self.assertEqual(rescore(self.manifest,result),result['summary'])

    def test_missing_duplicate_altered_rows_scores_and_candidate_diagnostics(self):
        result,_ = self.artificial_result()
        for mutation in ('missing','duplicate','score','baseline','bytes','family','diagnostics','config','hash'):
            bad = deepcopy(result)
            if mutation=='missing': bad['rows'].pop()
            elif mutation=='duplicate': bad['rows'][-1]=deepcopy(bad['rows'][0])
            elif mutation=='score': bad['rows'][0]['score']['metrics']['required_recall']['numerator']=99
            elif mutation=='baseline': bad['rows'][0]['baseline_version']='future'
            elif mutation=='bytes': bad['rows'][0]['serialized_bytes']+=1
            elif mutation=='family': bad['rows'][0]['family']='other'
            elif mutation=='diagnostics': bad['diagnostics']['negation-8']=['m000']
            elif mutation=='config': bad['configuration']['seed']=True
            else: bad['dataset_hash']='x'
            rehash(bad)
            with self.subTest(mutation=mutation),self.assertRaises(ArtifactError): rescore(self.manifest,bad)

    def test_applicability_tampering_and_malformed_inputs_rejected(self):
        result,_ = self.artificial_result()
        bad = deepcopy(result)
        row = next(r for r in bad['rows'] if r['outcome']['status']=='inapplicable')
        row['outcome']['status']='overflow'; rehash(bad)
        with self.assertRaises(ArtifactError): rescore(self.manifest,bad)
        for value in ({},[],None):
            with self.assertRaises(ArtifactError): rescore(self.manifest,value)

    def test_common_subset_paired_units_and_undefined_rates(self):
        result,_ = self.artificial_result(); a = analyze(self.manifest,result)
        self.assertEqual(a['summaries']['all']['B3']['applicable_tasks'],32)
        self.assertEqual(a['summaries']['all']['B0']['inapplicable_tasks'],2)
        self.assertTrue(all(v['applicable_tasks']==30 for v in a['summaries']['common'].values()))
        test = [v for v in a['families'].values() if v['split']=='test']
        self.assertEqual(len(test),9)
        self.assertTrue(all(set(v['pairs']['B2'])=={'short','long'} for v in test))
        self.assertIsNone(a['summaries']['test']['B2']['metrics']['recovery_correctness']['micro']['value'])
        self.assertEqual(a['summaries']['all']['B2']['metrics']['required_recall']['micro'],ratio(0,32))

    def test_latency_coverage_percentile_and_invalid_samples(self):
        result,obs = self.artificial_result(); values = timing_summary(result,obs)
        self.assertEqual(values['B0'],{'samples':60,'median_ns':1.5,'p95_ns':2})
        self.assertEqual(values['B3']['samples'],64)
        for mutation in ('missing','duplicate','negative','bool','binding'):
            bad = deepcopy(obs)
            if mutation=='missing': bad['samples'].pop()
            elif mutation=='duplicate': bad['samples'][-1]=bad['samples'][0]
            elif mutation=='negative': bad['samples'][0]['latency_ns']=-1
            elif mutation=='bool': bad['samples'][0]['repetition']=False
            else: bad['result_hash']='x'
            with self.subTest(mutation=mutation),self.assertRaises(ArtifactError): timing_summary(result,bad)

    def test_complete_artifacts_independent_verification_and_no_overwrite(self):
        result,obs = self.artificial_result(); out = self.root/'run'
        export(out,self.manifest,result,obs)
        self.assertEqual(verify(out,self.manifest)['rows'],128)
        original = (out/'results.json').read_bytes()
        with self.assertRaises(ArtifactError): export(out,self.manifest,result,obs)
        self.assertEqual((out/'results.json').read_bytes(),original)
        (out/'metrics.csv').write_text('altered\n')
        with self.assertRaises(ArtifactError): verify(out,self.manifest)

    def test_rehashed_derived_artifact_and_completion_traversal_rejected(self):
        result,obs = self.artificial_result(); out = self.root/'run'
        export(out,self.manifest,result,obs)
        (out/'analysis.json').write_text('{}\n')
        completion = json.loads((out/'complete.json').read_text())
        completion['files']['analysis.json']=sha256((out/'analysis.json').read_bytes()).hexdigest()
        (out/'complete.json').write_text(json.dumps(completion))
        with self.assertRaises(ArtifactError): verify(out,self.manifest)
        completion['files']['../outside']='x'
        (out/'complete.json').write_text(json.dumps(completion))
        with self.assertRaises(ArtifactError): verify(out,self.manifest)

    def test_dev_execution_recovery_determinism_and_bounded_ranking(self):
        lock = audit(self.manifest); lock['case_ids']=['negation-8','recovery-8']
        with patch('episodic_bench.campaign.audit',return_value=lock):
            first,obs = run(self.manifest); second,_ = run(self.manifest)
        self.assertEqual(encode(first),encode(second))
        self.assertEqual(len(obs['samples']),16)
        self.assertEqual(first['diagnostics']['negation-8'],['m000'])
        for row in first['rows']:
            if row['case']=='recovery-8':
                self.assertEqual(row['score']['metrics']['recovery_correctness'],ratio(1,1))
        c = deepcopy(next(c for c in self.manifest['cases'] if c['id']=='negation-80'))
        c['visible']['query']='documentation'
        visible = VisibleCase(encode(c['visible'])); path = self.root/'rank.db'; prepare(path,visible)
        with CheckpointStore(path) as store:
            ranked = ranked_ids(store,c['visible'])
        self.assertEqual(len(ranked),80)
        self.assertEqual(len(set(ranked)),80)

    def test_failure_attribution_lexical_cap_packing_and_unavailable(self):
        c = deepcopy(next(c for c in self.manifest['cases'] if c['id']=='negation-8'))
        result,_ = self.artificial_result()
        row = deepcopy(next(r for r in result['rows'] if r['case']==c['id'] and r['baseline']=='B2'))
        for ranked,cause in [([], 'lexical_miss'),(['m000'],'candidate_packing_loss'),([f'd{i}' for i in range(50)]+['m000'],'ranking_at_candidate_cap')]:
            self.assertEqual(failures(c,row,ranked)['missing'][0]['cause'],cause)
        row['baseline']='B1'
        self.assertEqual(failures(c,row,[])['missing'][0]['cause'],'recency_packing_loss')
        row['outcome']['status']='overflow'; row['outcome']['payload']=None; row['serialized_bytes']=None
        f = failures(c,row,[])
        self.assertEqual(f['missing'][0]['cause'],'overflow'); self.assertIsNone(f['occupancy'])
        c['oracle']['unavailable']=['m000']
        self.assertEqual(failures(c,row,[])['missing'][0]['cause'],'unavailable_source')

    def test_cli_audit_and_existing_destination_fail_without_execution(self):
        manifest = self.root/'manifest.json'; manifest.write_bytes(encode(self.manifest))
        for cmd,out,expected in [('audit',None,0),('run',self.root,5)]:
            args = [sys.executable,'-m','episodic_bench.campaign',cmd,'--manifest',str(manifest)]
            if out is not None: args += ['--out',str(out)]
            completed = subprocess.run(args,capture_output=True,text=True,timeout=20)
            self.assertEqual(completed.returncode,expected,completed.stderr)
