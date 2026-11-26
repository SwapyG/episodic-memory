"""P3B prospective behavioral acceptance, specified before live implementation."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from episodic_memory import StaleCheckpoint
from episodic_memory_codex import Adapter

ROOT = Path(__file__).resolve().parents[1]


class CheckpointAcceptance(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='.checkpoint-acceptance-', dir=ROOT)
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.git('init', '--quiet', '--template=')
        self.source = self.root / 'requirement.txt'
        self.source.write_text('Keep the current compatibility contract.\n')
        self.git('add', 'requirement.txt')
        self.git('commit', '--quiet', '-m', 'Acceptance starting state')
        self.adapter = Adapter(self.root)
        self.adapter.setup()

    def git(self, *args):
        return subprocess.check_output(['git', '-C', str(self.root), *args], stderr=subprocess.DEVNULL,
            env={'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
                 'GIT_AUTHOR_NAME': 'Acceptance', 'GIT_COMMITTER_NAME': 'Acceptance',
                 'GIT_AUTHOR_EMAIL': 'test@example.invalid', 'GIT_COMMITTER_EMAIL': 'test@example.invalid'})

    def save(self):
        return self.adapter.call('memory_checkpoint', {'action': 'save', 'task_id': 'acceptance',
            'checkpoint_id': 'first', 'expected_generation': 0, 'record_ids': [],
            'pending_steps': ['Continue maintenance'], 'state': {'progress': 'reviewed'}, 'reviewed': True})

    def resume(self):
        return Adapter(self.root).call('memory_checkpoint', {'action': 'resume', 'task_id': 'acceptance'})

    def test_tracked_change_rejected_and_exact_restoration_recovers(self):
        original = self.source.read_bytes()
        self.save()
        self.source.write_text('The requirement has changed.\n')
        with self.assertRaises(StaleCheckpoint):
            self.resume()
        self.source.write_bytes(original)
        self.assertEqual(self.resume()['state'], {'progress': 'reviewed'})

    def test_dirty_contents_are_distinct_not_just_a_dirty_flag(self):
        self.source.write_text('First uncommitted requirement.\n')
        self.save()
        self.source.write_text('Second uncommitted requirement.\n')
        with self.assertRaises(StaleCheckpoint):
            self.resume()
        self.source.write_text('First uncommitted requirement.\n')
        self.assertEqual(self.resume()['checkpoint']['generation'], 1)

    def test_legacy_head_only_checkpoint_cannot_claim_content_verification(self):
        with self.adapter.open() as store:
            store.create_episode(self.adapter.project, 'task:acceptance')
            store.checkpoint(self.adapter.project, 'task:acceptance', 'legacy', expected_generation=0,
                expected_last_sequence=0, record_ids=[], pending_steps=[], caller_state={'legacy': True},
                repository_fingerprint=self.git('rev-parse', 'HEAD').decode().strip())
        with self.assertRaises(StaleCheckpoint):
            self.resume()
        # Public core compatibility remains intact; no migration/deletion of history.
        with self.adapter.open() as store:
            result = store.resume(self.adapter.project, 'task:acceptance', self.git('rev-parse', 'HEAD').decode().strip())
        self.assertEqual(result.checkpoint.caller_state, {'legacy': True})

    def test_fresh_cli_process_refuses_changed_source_without_payload(self):
        self.save()
        private_marker = 'changed-content-that-must-not-appear-in-error'
        self.source.write_text(private_marker)
        result = subprocess.run([sys.executable, str(ROOT/'scripts/codex_memory.py'), 'call',
            '--root', str(self.root), '--tool', 'memory_checkpoint', '--arguments',
            json.dumps({'action': 'resume', 'task_id': 'acceptance'})], capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stderr.decode().strip(), 'StaleCheckpoint')
        self.assertNotIn(private_marker, result.stdout.decode() + result.stderr.decode())
