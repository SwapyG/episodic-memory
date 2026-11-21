from contextlib import redirect_stderr, redirect_stdout
from hashlib import sha256
import io
from pathlib import Path
import threading

from episodic_memory import CheckpointStore, InvalidInput, StorageFailure
from checkpoint_support import CheckpointTest


class D05Offline(CheckpointTest):
    def test_no_payload_logging_or_exception_disclosure(self):
        canary = 'SYNTHETIC_CHECKPOINT_CANARY_250'
        output, errors = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(errors):
            cp = self.checkpoint(caller_state={'private': canary})
            self.assertEqual(self.resume().checkpoint, cp)
            with self.assertRaises(InvalidInput) as raised:
                self.checkpoint('other', expected_generation=1, caller_state={'private': canary, 'bad': object()})
        self.assertNotIn(canary, str(raised.exception))
        self.assertEqual((output.getvalue(), errors.getvalue()), ('', ''))

    def test_connection_is_thread_confined_and_closed_store_rejected(self):
        self.checkpoint()
        errors = []
        def other_thread():
            try:
                self.resume()
            except Exception as error:
                errors.append(error)
        worker = threading.Thread(target=other_thread)
        worker.start(); worker.join(timeout=5)
        self.assertFalse(worker.is_alive())
        self.assertEqual(len(errors), 1)
        self.assertIsInstance(errors[0], StorageFailure)
        self.assertEqual(self.resume().checkpoint.generation, 1)
        self.store.close()
        with self.assertRaises(InvalidInput):
            self.resume()

    def test_prior_test_and_helper_bytes_unchanged(self):
        for name, digest in BASELINE.items():
            self.assertEqual(sha256(Path(name).read_bytes()).hexdigest(), digest, name)


# Captured before P1D edits; covers all 101 earlier tests and their helpers.
BASELINE = {'tests/measure_context.py': '2d1c981f048da9eae9c3431db4fee4ac39cd155abb18e8eaa841d3db847ccefd',
 'tests/measure_retrieval.py': 'f5a6a751686a8fef5f38c74c72c398387377d1d78ba6c6a5d1c22c3b3cb00975',
 'tests/record_support.py': '5401bb6aff3d5dae5f85d4e5317ed2ed73da6d09cb419dec281cfed23295e6e7',
 'tests/run_offline.py': 'ccb7003afb4e17352fbc3effec4b4c18957496668ba4eb71e8ec0c7b2ac16da5',
 'tests/support.py': 'cac698e6cb9fafef00e0f33c8e6ca4fd236839de603c0872b14ae06a808a22e1',
 'tests/test_context.py': '968ecd3e28171fc19e9a65b8044c04558fb65a32cfbd24ab22d572cedb2ca5f8',
 'tests/test_foundation.py': 'fd443e53d31e2ca8c6e11412d936b5efd41e8a4a85f3d7398b66b8c8e3eef633',
 'tests/test_offline.py': '96298a7b171376f310dd9a36b58c045c1bfda6b504b64f356793b68c50d3b4a0',
 'tests/test_record_offline.py': 'f35791c01955278359ec13da38ddc2d553b44a920b78e9cd894d4988c8839511',
 'tests/test_record_storage.py': '8a2fc2efca3469e293a8f49cf610306d6aee1fcbdcc4f1da005bd81f2ad5ab4d',
 'tests/test_records.py': '72d44186b1546d6b854f88a0850f0862eb3afed3e12ca66e990ac9ef489266ca',
 'tests/test_retrieval.py': '4aae99430420bb51f149bf9e1ba327a77f4be181fe9f97f3d6424457f5ecb52c',
 'tests/test_transactions.py': 'bbbd77aad68116c37ed0685fe6f80a38b737affee68dab40eb488958ff79fc74'}
