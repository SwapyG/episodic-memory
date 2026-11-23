import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from episodic_necessity.pilot import ROOT,load,materialize,evaluate,form
from episodic_coding.runtime import git
from episodic_memory import RecordStore

class N01Necessity(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='.p2e-test-',dir=ROOT);self.addCleanup(self.tmp.cleanup);self.p=Path(self.tmp.name)
    def test_registered_alternatives(self):
        for v in load()['patches']:
            p=self.p/v;materialize(p,v)
            self.assertEqual(evaluate(p)['verdict']['passed'],v in ('join','buffer'),v)
    def test_actual_git_and_documentation(self):
        p=self.p/'work';materialize(p,'unchanged')
        self.assertIn('UTF-8',git(p,'show','HEAD~1:DESIGN.md'))
        self.assertIn('does not revise version 1',(p/'DESIGN.md').read_text())
        self.assertEqual(git(p,'rev-list','--count','HEAD'),'2')
    def test_mandatory_protection(self):
        p=self.p/'work';materialize(p,'join');(p/'test_public.py').write_text('pass\n')
        with patch('episodic_necessity.pilot.subprocess.run') as r:
            with self.assertRaises(ValueError):evaluate(p)
            r.assert_not_called()
    def test_unregistered_source(self):
        p=self.p/'work';materialize(p,'join');(p/'api.py').write_text('raise RuntimeError()\n')
        with self.assertRaises(ValueError):evaluate(p)
    def test_reproducible_repository_and_verdict(self):
        a=self.p/'a';b=self.p/'b'
        self.assertEqual(materialize(a,'buffer'),materialize(b,'buffer'))
        self.assertEqual(evaluate(a),evaluate(b))
    def test_equal_formation_and_explicit_supersession(self):
        a=form(self.p/'notes','notebook');b=form(self.p/'db','runtime')
        self.assertEqual(a['source_digest'],b['source_digest'])
        notes=[json.loads(l) for l in (self.p/'notes/notes.jsonl').read_text().splitlines()]
        with RecordStore(self.p/'db/memory.db') as s:
            for e in notes:self.assertEqual(s.get_record('calibration',e['id']).text,e['text'])
            self.assertEqual(s.get_record('calibration','s2-draft').state,'superseded')
        self.assertEqual((len(a['operations']),len(b['operations'])),(4,10))
    def test_reacquisition_is_not_privileged(self):
        r=form(self.p/'source','reacquisition')
        self.assertEqual(json.loads((self.p/'source/transcript.json').read_text()),load()['observations'])
        self.assertEqual(r['human_cost'],'NOT_MEASURED')
    def test_repository_control_creates_no_memory(self):
        r=form(self.p/'none','repository');self.assertEqual(r['operations'],[]);self.assertEqual(r['stored_bytes'],0)
