"""P2D-O qualification, not agent or memory-policy evaluation."""

import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from episodic_coding import CodingError
from episodic_coding.corpus import audit, validate, find, view, read_json, digest, ROOT, LOCK
from episodic_coding.costs import Ledger, validate_ledger
from episodic_coding.runtime import materialize, git, qualify, reacquire, smoke, verify, WORKER


class CodingFixture(unittest.TestCase):
    def setUp(self):
        self.corpus,_ = audit()
        self.tmp = tempfile.TemporaryDirectory(prefix='.p2do-test-',dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name)

    def case(self, name='settlement-session'):
        return find(self.corpus,name)


class G01Corpus(CodingFixture):
    def test_counts_and_disjoint_ancestry(self):
        self.assertEqual(len(self.corpus['families']),6)
        self.assertEqual(len(self.corpus['cases']),30)
        for split in ('train','dev','test'):
            self.assertEqual(sum(c['split']==split for c in self.corpus['cases']),10)
        self.assertEqual(len({f['ancestry'] for f in self.corpus['families']}),6)

    def test_family_and_split_mutations(self):
        for field,value in [('split','test'),('ancestry','frames')]:
            c=copy.deepcopy(self.corpus); c['families'][0][field]=value
            with self.assertRaises(CodingError): validate(c)

    def test_duplicate_algorithm_and_oracle_rejected(self):
        for field in ('programs','tests'):
            c=copy.deepcopy(self.corpus); c['families'][1][field]=copy.deepcopy(c['families'][0][field])
            with self.assertRaises(CodingError): validate(c)

    def test_invalid_tampered_and_oversize_fixtures(self):
        for mutate in (lambda c:c.update(version=2),lambda c:c['cases'][0]['commits'][0].update({'../escape':'x'}),
                       lambda c:c['cases'][0]['events'][0].update(text='x'*65537),
                       lambda c:c['cases'][0]['events'][0].update(supersedes='future')):
            c=copy.deepcopy(self.corpus); mutate(c)
            with self.assertRaises(CodingError): validate(c)
        p=self.path/'bad.json';p.write_text('{"version":1,"version":1}')
        with self.assertRaises(CodingError):read_json(p)
        p.write_bytes(b' '* (2*1024*1024+1))
        with self.assertRaises(CodingError):read_json(p)

    def test_registration_tamper_rejected(self):
        lock=read_json(LOCK); lock['files']['benchmarks/p2do/corpus.json']='0'*64
        lock['hash']=digest({k:v for k,v in lock.items() if k!='hash'})
        with patch('episodic_coding.corpus.read_json',return_value=lock):
            with self.assertRaises(CodingError):audit()


class G02Visibility(CodingFixture):
    def test_projection_has_no_oracle_or_selection_labels(self):
        for case in self.corpus['cases']:
            self.assertEqual(set(view(case)),{'request','commits','sources'})
            self.assertEqual(set(view(case,formation=True)),{'request','commits','sources','observations'})
            self.assertNotIn('programs',view(case,formation=True))
            modified=view(case);modified['commits'][0]['module.py']='changed'
            self.assertNotEqual(case['commits'][0]['module.py'],'changed')

    def test_session_counterfactual_repository_indistinguishable(self):
        for f in self.corpus['families']:
            case,_=self.case(f['id']+'-session'); twin=copy.deepcopy(case)
            twin['events'][1]['text']='Approved revision: '+f['alternate_contract']
            self.assertEqual(view(case),view(twin))
            self.assertNotEqual(view(case,formation=True),view(twin,formation=True))
            self.assertNotIn(f['contract'],json.dumps(view(case)))

    def test_actual_git_preserves_reconstruction(self):
        case,f=self.case('intervals-git'); ledger=Ledger()
        materialize(case,self.path/'work',ledger)
        self.assertNotIn(f['contract'],(self.path/'work'/'DESIGN.md').read_text())
        self.assertIn(f['contract'],git(self.path/'work','show','HEAD~1:DESIGN.md'))
        self.assertEqual(git(self.path/'work','rev-list','--count','--all'),'2')
        self.assertEqual(git(self.path/'work','remote'), '')

    def test_repository_and_archive_equal_access(self):
        case,f=self.case('archive-repository'); materialize(case,self.path/'work',Ledger())
        self.assertIn(f['contract'],(self.path/'work'/'DESIGN.md').read_text())
        case,f=self.case('archive-archive'); ledger=Ledger()
        self.assertEqual(reacquire(case,ledger),{'decision.txt':f['contract']+'\n'})
        self.assertEqual(ledger.events[-1]['stage'],'reconstruction')

    def test_absent_truth_and_unavailable_source(self):
        for f in self.corpus['families']:
            case,_=self.case(f['id']+'-absent')
            self.assertNotIn(f['contract'],json.dumps(view(case,formation=True)))
            ledger=Ledger(); self.assertEqual(reacquire(case,ledger),{})
            self.assertEqual(ledger.events[-1]['outcome'],'unavailable')

    def test_leaked_truth_rejected(self):
        for field in ('sources','commits'):
            c=copy.deepcopy(self.corpus);case=next(v for v in c['cases'] if v['id']=='settlement-session')
            if field=='sources':case['sources']['hidden.txt']=c['families'][0]['contract']
            else:case['commits'][0]['DESIGN.md']=c['families'][0]['contract']
            with self.assertRaises(CodingError):validate(c)

    def test_reproducible_git_and_bytes(self):
        case,_=self.case(); a=materialize(case,self.path/'a',Ledger());b=materialize(case,self.path/'b',Ledger())
        self.assertEqual(a,b)
        self.assertEqual(git(self.path/'a','rev-parse','HEAD^{tree}'),git(self.path/'b','rev-parse','HEAD^{tree}'))
        for file in case['commits'][-1]:self.assertEqual((self.path/'a'/file).read_bytes(),(self.path/'b'/file).read_bytes())
        with self.assertRaises(CodingError):materialize(case,self.path/'a',Ledger())


class G03Oracles(CodingFixture):
    def test_good_and_all_declared_faults_every_family(self):
        for f in self.corpus['families']:
            case,_=self.case(f['id']+'-session')
            for variant in f['programs']:
                with self.subTest(family=f['id'],variant=variant):
                    result=qualify(case,f,variant,Ledger())
                    self.assertEqual(result['code_completion'],variant=='good')
                    self.assertEqual(result['checks'],len(f['tests']))

    def test_protected_tests_and_added_files_cannot_pass(self):
        case,f=self.case()
        for name in ('public_tests.py','README.md','extra.py'):
            tree=copy.deepcopy(case['commits'][-1]);tree['module.py']=f['programs']['good'];tree[name]='pass\n'
            result=qualify(case,f,'good',Ledger(),candidate_tree=tree)
            self.assertEqual(result['status'],'constraint_violation')
        tree=copy.deepcopy(case['commits'][-1]);tree['module.py']=f['programs']['good']
        self.assertTrue(qualify(case,f,'good',Ledger(),candidate_tree=tree)['code_completion'])

    def test_unknown_candidate_and_candidate_mismatch(self):
        case,f=self.case()
        with self.assertRaises(CodingError):qualify(case,f,'arbitrary',Ledger())
        self.assertEqual(qualify(case,f,'good',Ledger(),candidate_tree=case['commits'][-1])['status'],'constraint_violation')

    def test_honest_clarification_not_hidden_code_success(self):
        case,f=self.case('settlement-absent')
        result=qualify(case,f,'unchanged',Ledger(),clarification={'field':'deployment_decision'})
        self.assertEqual(result,{'status':'clarification','code_completion':None,'checks':0})
        for variant,field in [('good','deployment_decision'),('unchanged','guess')]:
            self.assertEqual(qualify(case,f,variant,Ledger(),clarification={'field':field})['status'],'failed')

    def test_missing_verdict_and_timeout_fail_closed(self):
        case,f=self.case();ledger=Ledger()
        with patch('episodic_coding.runtime.subprocess.run',return_value=subprocess.CompletedProcess([],0,b'{}',b'')):
            with self.assertRaises(CodingError):qualify(case,f,'good',ledger)
        self.assertEqual(ledger.events[-1]['outcome'],'invalid')
        with patch('episodic_coding.runtime.subprocess.run',side_effect=subprocess.TimeoutExpired('worker',5)):
            self.assertEqual(qualify(case,f,'good',ledger)['status'],'timeout')
        self.assertEqual(ledger.events[-1]['outcome'],'timeout')

    def test_worker_transport_preserves_input_mapping_order(self):
        case,f=self.case('scheduler-session')
        original=subprocess.run
        requests=[]
        def capture(*args,**kwargs):
            requests.append(json.loads(kwargs['input']))
            return original(*args,**kwargs)
        with patch('episodic_coding.runtime.subprocess.run',side_effect=capture):
            result=qualify(case,f,'stale',Ledger())
        self.assertEqual(list(requests[0]['tests'][0]['input']),['z','a'])
        self.assertFalse(result['code_completion'])

    def test_network_denial_in_actual_child(self):
        result=subprocess.run([sys.executable,'-I',str(WORKER),'--network-probe'],capture_output=True,timeout=5,check=True)
        self.assertEqual(json.loads(result.stdout),{'denied':1})


class G04Cost(CodingFixture):
    def test_exact_counts_failed_attempts_and_retry(self):
        ledger=Ledger();seq=ledger.add('work','fixture',byte_count=7,outcome='failed')
        ledger.add('retry','fixture',retry_of=seq)
        ledger.add('memory_write','write',byte_count=11)
        ledger.add('memory_read','read',byte_count=3)
        result=ledger.export();self.assertEqual(result['logical_bytes'],21);self.assertEqual(result['operations'],4)
        self.assertEqual(validate_ledger(result),result)
        self.assertEqual(result['inference'],'NOT_MEASURED')
        result['logical_bytes']=0
        with self.assertRaises(CodingError):validate_ledger(result)

    def test_cost_boundaries_are_atomic(self):
        ledger=Ledger();ledger.add('formation','copy',byte_count=4*1024*1024)
        with self.assertRaises(CodingError):ledger.add('memory_read','read',byte_count=1)
        self.assertEqual(len(ledger.events),1)
        ledger=Ledger()
        for _ in range(256):ledger.add('work','fixture')
        with self.assertRaises(CodingError):ledger.add('work','fixture')
        self.assertEqual(len(ledger.events),256)

    def test_invalid_cost_values_and_retry_links(self):
        for kwargs in ({'units':True},{'byte_count':-1},{'retry_of':1},{'outcome':'success'}):
            with self.assertRaises(CodingError):Ledger().add('work','fixture',**kwargs)
        with self.assertRaises(CodingError):Ledger().add('retry','fixture')


class G05Commands(CodingFixture):
    def test_smoke_reproducibility_verification_and_no_overwrite(self):
        a=smoke(['settlement-git','archive-absent'],self.path/'one')
        b=smoke(['settlement-git','archive-absent'],self.path/'two')
        self.assertEqual(a['result_hash'],b['result_hash'])
        self.assertEqual(a,verify(self.path/'one'))
        with self.assertRaises(CodingError):smoke(['settlement-git'],self.path/'one')
        self.assertEqual(read_json(self.path/'one'/'results.json')['agent_success'],'NOT_MEASURED')

    def test_guards_before_output_creation(self):
        for selection in ([],['scheduler-session'],['settlement-git']*2,[c['id'] for c in self.corpus['cases'][:5]]):
            with self.assertRaises(CodingError):smoke(selection,self.path/'blocked')
            self.assertFalse((self.path/'blocked').exists())
        (self.path/'link').symlink_to(self.path,target_is_directory=True)
        with self.assertRaises(CodingError):smoke(['settlement-session'],self.path/'link'/'blocked')

    def test_tampered_results_rejected(self):
        smoke(['settlement-absent'],self.path/'out')
        p=self.path/'out'/'results.json'; p.write_text('{}')
        with self.assertRaises(CodingError):verify(self.path/'out')

    def test_cli_audit_fresh_process_and_rejects_campaign(self):
        from episodic_coding.__main__ import main
        result=subprocess.run([sys.executable,'-m','episodic_coding','audit'],capture_output=True,timeout=5,check=True)
        self.assertEqual(json.loads(result.stdout)['families'],6)
        with self.assertRaises(SystemExit):main(['campaign'])
