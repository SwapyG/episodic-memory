import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from episodic_pilot import PilotError
from episodic_pilot.harness import ROOT,catalog,materialize,evaluate,form,snapshot,clarification
from episodic_coding.runtime import git
from episodic_memory import RecordStore


class W01Pilot(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='.p2dw-test-',dir=ROOT)
        self.addCleanup(self.tmp.cleanup);self.path=Path(self.tmp.name)

    def test_all_trusted_alternatives(self):
        for t in catalog()['pilots']:
            for variant in t['patches']:
                with self.subTest(task=t['id'],variant=variant):
                    p=self.path/(t['id']+variant);materialize(t['id'],p,variant)
                    r=evaluate(t['id'],p)
                    self.assertEqual(r['verdict']['passed'],variant.startswith('alternative'))
                    self.assertEqual(r['verdict']['tests'],3)

    def test_working_base_regressions(self):
        for t in catalog()['pilots']:
            p=self.path/t['id'];materialize(t['id'],p)
            r=evaluate(t['id'],p)['verdict']
            self.assertEqual(r['failures']+r['errors'],1)
            # Only the maintenance check fails: both existing tests pass.

    def test_public_test_tamper_blocks_execution(self):
        p=self.path/'r';materialize('csv_export',p,'alternative_a')
        (p/'test_public.py').write_text('pass\n')
        with patch('episodic_pilot.harness.subprocess.run') as run:
            with self.assertRaises(PilotError):evaluate('csv_export',p)
            run.assert_not_called()

    def test_arbitrary_source_and_extra_file_rejected(self):
        for extra in (False,True):
            p=self.path/str(extra);materialize('csv_export',p,'alternative_a')
            (p/('extra.py' if extra else 'cells.py')).write_text('raise RuntimeError()\n')
            with self.assertRaises(PilotError):evaluate('csv_export',p)

    def test_symlinks_rejected(self):
        p=self.path/'r';materialize('csv_export',p,'alternative_a')
        (p/'extra').symlink_to(p/'cells.py')
        with self.assertRaises(PilotError):evaluate('csv_export',p)

    def test_repeat_and_git_provenance(self):
        p=self.path/'r';q=self.path/'s'
        a=materialize('cache_capacity',p,'alternative_a');b=materialize('cache_capacity',q,'alternative_a')
        self.assertEqual(a,b);self.assertEqual(git(p,'rev-list','--count','HEAD'),'2')
        self.assertIn('FIFO',git(p,'show','HEAD:DESIGN.md'))
        r=evaluate('cache_capacity',p);s=evaluate('cache_capacity',q)
        r.pop('elapsed_ns');s.pop('elapsed_ns');self.assertEqual(r,s)

    def test_clarification_not_success(self):
        p=self.path/'r';materialize('csv_export',p)
        r=clarification('csv_export',p,'Which deployment date is approved?')
        self.assertFalse(r['code_success']);self.assertEqual(r['appropriateness'],'NOT_SCORED')
        with self.assertRaises(PilotError):clarification('csv_export',p,{})

    def test_notebook_runtime_same_observations(self):
        a=form('inventory_batch','notebook',self.path/'notes')
        b=form('inventory_batch','runtime',self.path/'db')
        self.assertEqual(a['source_digest'],b['source_digest'])
        notes=[json.loads(l) for l in (self.path/'notes/notebook.jsonl').read_text().splitlines()]
        self.assertEqual(len(a['operations']),4);self.assertEqual(len(b['operations']),10)
        with RecordStore(self.path/'db/memory.db') as store:
            for n in notes:self.assertEqual(store.get_record('pilot',n['id']).text,n['text'])
            self.assertEqual(store.get_record('pilot','obs-0').state,'superseded')

    def test_formation_none_and_reacquisition(self):
        a=form('csv_export','none',self.path/'none');b=form('csv_export','reacquisition',self.path/'source')
        self.assertEqual(a['operations'],[]);self.assertEqual(len(b['operations']),1)
        self.assertEqual(a['human_minutes'],'NOT_MEASURED')

    def test_bad_verdict_cannot_pass(self):
        from subprocess import CompletedProcess
        p=self.path/'r';materialize('csv_export',p,'alternative_a')
        with patch('episodic_pilot.harness.subprocess.run',return_value=CompletedProcess([],0,b'{}',b'')):
            with self.assertRaises(PilotError):evaluate('csv_export',p)
