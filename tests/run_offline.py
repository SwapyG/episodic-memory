"""Run stdlib unittest with all socket audit events denied and counted."""

import sys
import unittest

attempts = []


def deny_network(event, args):
    if event.startswith('socket.'):
        attempts.append(event)
        raise RuntimeError('network disabled in test runner')


sys.addaudithook(deny_network)
suite = unittest.defaultTestLoader.discover('tests', pattern='test_*.py')
result = unittest.TextTestRunner(verbosity=2).run(suite)
print(f'Network audit attempts: {len(attempts)}')
sys.exit(0 if result.wasSuccessful() and not attempts else 1)
