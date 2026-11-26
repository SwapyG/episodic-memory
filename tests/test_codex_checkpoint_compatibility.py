"""Offline edge cases for the P3B adapter-only continuation contract."""
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

from episodic_memory import (BudgetExceeded, EventInput, RecordInput, SourceRef,
    StaleCheckpoint, StorageFailure, SchemaIncompatible, InvalidInput)
from episodic_memory.checkpoint_types import state_json
from episodic_memory_codex import Adapter, encoded
from episodic_memory_codex import compatibility
import test_codex_checkpoint_acceptance as acceptance


class TrackedCompatibility(unittest.TestCase):
    setUp = acceptance.CheckpointAcceptance.setUp
    git = acceptance.CheckpointAcceptance.git
    save = acceptance.CheckpointAcceptance.save
    resume = acceptance.CheckpointAcceptance.resume

    def arguments(self, **changes):
        result = {'action': 'save', 'task_id': 'acceptance', 'checkpoint_id': 'first',
                  'expected_generation': 0, 'record_ids': [], 'pending_steps': [],
                  'state': {'progress': 'reviewed'}, 'reviewed': True}
        result.update(changes)
        return result

    def test_clean_replay_and_untracked_files_do_not_invalidate(self):
        self.save()
        self.assertEqual(self.save()['generation'], 1)
        (self.root/'untracked.txt').write_text('Not part of the tracked contract.')
        os.utime(self.source, None)
        first = self.resume()
        self.assertEqual(first, self.resume())
        self.assertTrue(first['compatibility']['tracked_state_verified'])

    def test_changed_head_even_with_same_files_is_stale(self):
        self.save()
        self.git('commit', '--allow-empty', '--quiet', '-m', 'New revision')
        with self.assertRaises(StaleCheckpoint): self.resume()

    def test_tracked_deletion_and_restore(self):
        original = self.source.read_bytes(); self.save(); self.source.unlink()
        with self.assertRaises(StaleCheckpoint): self.resume()
        self.source.write_bytes(original)
        self.assertEqual(self.resume()['checkpoint']['generation'], 1)

    def test_staged_deletion_with_retained_file_is_stale(self):
        self.save(); self.git('rm', '--cached', '--quiet', 'requirement.txt')
        with self.assertRaises(StaleCheckpoint): self.resume()
        # The HEAD/index union must still cover the staged-deleted working file.
        self.adapter.call('memory_checkpoint', self.arguments(checkpoint_id='second', expected_generation=1))
        self.source.write_text('Changed after staged deletion.')
        with self.assertRaises(StaleCheckpoint): self.resume()

    def test_staged_addition_is_tracked(self):
        self.save(); added = self.root/'addition.txt'; added.write_text('Initial staged value.')
        self.git('add', 'addition.txt')
        with self.assertRaises(StaleCheckpoint): self.resume()
        self.adapter.call('memory_checkpoint', self.arguments(checkpoint_id='second', expected_generation=1))
        added.write_text('Changed staged file.')
        with self.assertRaises(StaleCheckpoint): self.resume()

    def test_index_change_is_stale_even_if_working_bytes_restored(self):
        original = self.source.read_bytes(); self.save()
        self.source.write_text('Staged revision.'); self.git('add', 'requirement.txt')
        self.source.write_bytes(original)
        with self.assertRaises(StaleCheckpoint): self.resume()
        self.git('restore', '--staged', 'requirement.txt')
        self.assertEqual(self.resume()['state'], {'progress': 'reviewed'})

    def test_executable_change_is_stale(self):
        self.save(); self.source.chmod(0o755)
        with self.assertRaises(StaleCheckpoint): self.resume()

    def test_lost_local_git_is_not_compatible(self):
        self.save(); (self.root/'.git').rename(self.root/'.retained-git')
        with self.assertRaises(StaleCheckpoint): self.resume()

    def test_non_git_and_legacy_non_git_are_explicitly_unverified(self):
        (self.root/'.git').rename(self.root/'.retained-git')
        self.save(); self.source.write_text('Non-Git content is outside the contract.')
        self.assertFalse(self.resume()['compatibility']['tracked_state_verified'])
        with self.adapter.open() as s:
            s.checkpoint(self.adapter.project, 'task:acceptance', 'legacy', expected_generation=1,
                expected_last_sequence=0, record_ids=[], pending_steps=[], caller_state={'legacy': True},
                repository_fingerprint=self.adapter.fingerprint())
        value = self.resume()
        self.assertEqual(value['state'], {'legacy': True})
        self.assertFalse(value['compatibility']['tracked_state_verified'])

    def test_symlink_file_and_directory_fail_closed(self):
        self.source.unlink(); self.source.symlink_to(self.root/'.local/episodic-memory/memory.db')
        with self.assertRaises(StorageFailure): self.save()
        self.source.unlink(); self.source.write_text('Restored.')
        folder = self.root/'nested'; folder.mkdir(); (folder/'source').write_text('Tracked child.')
        self.git('add', 'nested/source'); self.git('commit', '--quiet', '-m', 'Nested tracked file')
        folder.rename(self.root/'retained-nested'); folder.symlink_to(self.root/'retained-nested', target_is_directory=True)
        with self.assertRaises(StorageFailure): self.save()

    def test_hardlink_and_unreadable_file_fail_closed(self):
        link = self.root/'alias'; os.link(self.source, link)
        with self.assertRaises(StorageFailure): self.save()
        link.unlink(); self.source.chmod(0)
        try:
            with self.assertRaises(StorageFailure): self.save()
        finally: self.source.chmod(0o644)

    def test_resource_limits_and_timeout(self):
        size = self.source.stat().st_size
        for setting, limit in [('MAX_FILE_BYTES', size-1), ('MAX_TOTAL_BYTES', size-1),
                               ('MAX_PATHS', 0), ('MAX_METADATA', 8)]:
            with self.subTest(setting=setting), patch.object(compatibility, setting, limit):
                with self.assertRaises(BudgetExceeded): self.save()
        with patch.object(compatibility, 'TIMEOUT_SECONDS', 0):
            with self.assertRaises(StorageFailure): self.save()
        with patch.object(compatibility, 'MAX_FILE_BYTES', size), patch.object(compatibility, 'MAX_TOTAL_BYTES', size):
            self.save()
        self.assertEqual(self.resume()['checkpoint']['generation'], 1)

    def test_unicode_and_original_state_depth_boundaries_round_trip(self):
        value = {'adapter_checkpoint_version': 'ordinary user field', 'text': '文'}
        for _ in range(12): value = {'nested': value}
        state_json([], value)  # Public core validation succeeds before wrapping.
        self.adapter.call('memory_checkpoint', self.arguments(state=value))
        self.assertEqual(self.resume()['state'], value)
        value = {'text': '文' * 2700}
        self.assertLess(len(encoded(value)), 8192)
        self.adapter.call('memory_checkpoint', self.arguments(checkpoint_id='second', expected_generation=1, state=value))
        self.assertEqual(self.resume()['state'], value)
        with self.assertRaises(BudgetExceeded):
            self.adapter.call('memory_checkpoint', self.arguments(state={'text': '文' * 2731}))
        with self.assertRaises(InvalidInput):
            self.adapter.call('memory_checkpoint', self.arguments(state={'integer': 2**80}))

    def test_unknown_envelope_format_is_rejected(self):
        with self.adapter.open() as s:
            s.create_episode(self.adapter.project, 'task:acceptance')
            s.checkpoint(self.adapter.project, 'task:acceptance', 'unknown', expected_generation=0,
                expected_last_sequence=0, record_ids=[], pending_steps=[],
                caller_state={'adapter_checkpoint_version': 99}, repository_fingerprint=self.adapter.fingerprint())
        with self.assertRaises(SchemaIncompatible): self.resume()

    def test_head_bound_native_record_eligibility_is_preserved(self):
        head = self.adapter.fingerprint()
        with self.adapter.open() as s:
            s.create_episode(self.adapter.project, 'native')
            e = s.append_events(self.adapter.project, 'native', [EventInput('source', 'instruction', 'Use this revision.')]).events[0]
            s.put_records(self.adapter.project, [RecordInput('native', 'requirement', e.payload,
                (SourceRef(e.event_id),), repository_fingerprint=head)])
        self.adapter.call('memory_checkpoint', self.arguments(record_ids=['native']))
        self.assertEqual(self.resume()['selected'][0]['repository_fingerprint'], head)
        self.assertEqual(self.adapter.call('memory_search', {'query': 'revision'})['active_context']['records'][0]['record_id'], 'native')

    def test_corrupt_inner_state_fails_with_typed_diagnostic(self):
        head = self.adapter.fingerprint()
        snapshot = compatibility.tracked_state(self.root, head)
        for n, value in enumerate(('{bad', 'null', '[' * 2000 + '0' + ']' * 2000, 'x' * 8193)):
            with self.subTest(value_number=n):
                with self.adapter.open() as s:
                    s.create_episode(self.adapter.project, 'task:acceptance')
                    s.checkpoint(self.adapter.project, 'task:acceptance', 'bad-' + str(n), expected_generation=n,
                        expected_last_sequence=0, record_ids=[], pending_steps=[], caller_state={
                            'adapter_checkpoint_version': 1, 'repository_state': snapshot, 'caller_state_json': value},
                        repository_fingerprint=head)
                with self.assertRaises(SchemaIncompatible): self.resume()

    def test_simulated_metadata_change_aborts_without_new_generation(self):
        self.save(); real = compatibility._git; reads = 0
        def changing(root, args, deadline):
            nonlocal reads
            output = real(root, args, deadline)
            if args[0] == 'ls-files':
                reads += 1
                if reads == 2: return output + b'changed'
            return output
        with patch.object(compatibility, '_git', side_effect=changing):
            with self.assertRaises(StorageFailure):
                self.adapter.call('memory_checkpoint', self.arguments(checkpoint_id='second', expected_generation=1))
        self.assertEqual(self.resume()['checkpoint']['generation'], 1)

    def test_competing_cli_writers_preserve_one_generation(self):
        processes = []
        try:
            for name in ('writer-a', 'writer-b'):
                command = [sys.executable, str(acceptance.ROOT/'scripts/codex_memory.py'), 'call',
                    '--root', str(self.root), '--tool', 'memory_checkpoint',
                    '--arguments', json.dumps(self.arguments(checkpoint_id=name))]
                processes.append(subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE))
            results = [(p, p.communicate(timeout=10)) for p in processes]
            self.assertEqual(sorted(p.returncode for p in processes), [0, 2])
            failed = next(output for p, output in results if p.returncode == 2)
            self.assertEqual(failed[1].decode().strip(), 'GenerationConflict')
            self.assertEqual(self.resume()['checkpoint']['generation'], 1)
        finally:
            for p in processes:
                if p.poll() is None: p.kill(); p.communicate()
