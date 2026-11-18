# Episodic Memory for Long-Horizon AI Agents

An independent, local-first, model-agnostic research project investigating how coding agents can retain task-critical information across sessions at lower total cost per successful task, subject to an acceptable task-success rate.

**Status: P1A storage foundation implemented.** The local automated acceptance results and limitations are recorded in [P1A_REPORT.md](docs/P1A_REPORT.md). No typed-memory retrieval, context assembly, checkpoints, model integration, benchmark results, or performance improvement claim exists. P1B and every subsequent pass require separate approval.

The proposed runtime uses Python and SQLite with FTS, runs on demand, and requires no server, GPU, paid service, or private backend. Phase 0 uses no API calls. Future optional model experiments require explicit budgets and approval; the core remains provider-independent.

Start with the [problem statement](docs/PROBLEM_STATEMENT.md), [requirements](docs/REQUIREMENTS.md), and [architecture](docs/ARCHITECTURE.md). Research design is in the [hypotheses](docs/RESEARCH_HYPOTHESES.md), [benchmark protocol](docs/BENCHMARK_PROTOCOL.md), and [prior-art evidence register](docs/PRIOR_ART.md). See the [failure model](docs/THREAT_AND_FAILURE_MODEL.md), [roadmap](docs/IMPLEMENTATION_ROADMAP.md), and [engineering rules](AGENTS.md).

Phase 0 inspection found an empty working tree containing only `.git`, on unborn branch `master`, with no commits or implementation to validate. Previous experiments are historical references only; none were inspected or imported. No license has yet been selected: an intended open-source release does not itself grant a license.

Phase 1 is divided into P1A storage/ingestion, P1B records/retrieval, P1C byte-bounded assembly, and P1D checkpoint/restart. Initial defaults and planned test ownership are in [requirements](docs/REQUIREMENTS.md); schema and serialization contracts are in [architecture](docs/ARCHITECTURE.md). Minimum runtime state excludes governance/audit infrastructure; research instrumentation and model-based processing remain optional. A local probe observed Python 3.14.5 and SQLite 3.53.4 with working in-memory FTS5; broader support and disk durability are untested.

The package uses standard-library runtime dependencies only. Python 3.12+ is the target; observed testing used Python 3.14.5 / SQLite 3.53.4 on this local macOS environment. Database schema, API contract and event schema are version 1; package version is 0.1.0. There are no automatic migrations.

Run from the repository root without installing packages:

```sh
PYTHONPATH=src python3 tests/run_offline.py
python3 -m compileall -q src tests
```

The public API exports `Store`, `Config`, `EventInput`, immutable `Event`/`AppendResult`, and typed exceptions. Use one Store per thread/process, close it with a context manager, and use a trusted ordinary local path whose parent already exists. Example Python code (run with `PYTHONPATH=src`):

```python
from episodic_memory import EventInput, Store

with Store("memory.db") as store:
    store.create_project("example", "synthetic:example")
    store.create_episode("example", "first")
    result = store.append_events(
        "example", "first",
        [EventInput("constraint-1", "instruction", "Do not exceed 250 ms.")],
        expected_last_sequence=0,
    )
    events = store.read_events("example", "first", after_sequence=0, limit=100)
    assert events == result.events
```

Defaults: 65536 UTF-8 payload bytes, 100 events per batch, 3000 ms busy timeout. `Config` permits lowering these ceilings; `Config.from_mapping` rejects unknown configuration keys. Exact replay returns the original events even after later writes; `AppendResult.last_sequence` is the maximum sequence in the returned batch, not a live episode head. `read_events` is bounded source-row access, not P1B search. Sequence numbers, not clock time, order events.

Database ownership is enforced with foreign keys; accepted events have no public update/delete API. Raw SQLite access can still change files. SHA-256 payload hashes are checked on event read/replay but do not authenticate data or cover all metadata. WAL/FULL settings and local process-kill tests do not guarantee durability across power loss or every filesystem. Caller input is stored verbatim: redact secrets before calling the API; this runtime supplies no automatic redactor.

Packaging metadata uses setuptools as a build-only dependency. It is not installed in the observed environment; wheel build/installation was not attempted. Source-tree import and execution need no installation, network, or build backend.
