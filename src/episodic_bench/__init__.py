"""Offline evaluation tools, separate from the model-agnostic memory runtime."""

VERSION = 'p2a-1'
BASELINES = {'B0': 'full-1', 'B1': 'recent-1', 'B2': 'fts-1', 'B3': 'current-v1'}


class BenchmarkError(Exception):
    """Payload-free benchmark validation failure."""


class ManifestError(BenchmarkError):
    pass


class ConfigurationError(BenchmarkError):
    pass


class ArtifactError(BenchmarkError):
    pass
