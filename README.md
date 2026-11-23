# Episodic Memory for Long-Horizon AI Agents

An independent, local-first, model-agnostic research project investigating how coding agents can retain task-critical information across sessions at lower total cost per successful task, subject to an acceptable task-success rate.

**Status: P2B controlled offline evaluation completed locally.** Evidence, negative findings and verification are in [P2B_REPORT.md](docs/P2B_REPORT.md), with [per-case observations](docs/P2B_CASE_RESULTS.md). The 32-case campaign reproduced identical deterministic results; all 172 tests passed, including the unchanged 159-test baseline. Frozen P2A policies and its smoke CLI remain unchanged. Agent task success and inference economics are not measured. Work stops here pending separate authorization.

The proposed runtime uses Python and SQLite with FTS, runs on demand, and requires no server, GPU, paid service, or private backend. Phase 0 uses no API calls. Future optional model experiments require explicit budgets and approval; the core remains provider-independent.

Start with the [problem statement](docs/PROBLEM_STATEMENT.md), [requirements](docs/REQUIREMENTS.md), and [architecture](docs/ARCHITECTURE.md). Research design is in the [hypotheses](docs/RESEARCH_HYPOTHESES.md), [benchmark protocol](docs/BENCHMARK_PROTOCOL.md), and [prior-art evidence register](docs/PRIOR_ART.md). See the [failure model](docs/THREAT_AND_FAILURE_MODEL.md), [roadmap](docs/IMPLEMENTATION_ROADMAP.md), and [engineering rules](AGENTS.md).

Phase 0 inspection found an empty working tree containing only `.git`, on unborn branch `master`, with no commits or implementation to validate. Previous experiments are historical references only; none were inspected or imported. No license has yet been selected: an intended open-source release does not itself grant a license.

Phase 1 is divided into P1A storage/ingestion, P1B records/retrieval, P1C byte-bounded assembly, and P1D checkpoint/restart. Initial defaults and planned test ownership are in [requirements](docs/REQUIREMENTS.md); schema and serialization contracts are in [architecture](docs/ARCHITECTURE.md). Minimum runtime state excludes governance/audit infrastructure; research instrumentation and model-based processing remain optional. A local probe observed Python 3.14.5 and SQLite 3.53.4 with working in-memory FTS5; broader platform support and power-loss durability remain untested.

The package uses standard-library runtime dependencies only. Python 3.12+ is the target; observed testing used Python 3.14.5 / SQLite 3.53.4 on this local macOS environment. Store uses database schema 1; RecordStore uses schema 2; CheckpointStore uses schema 3. API/event schema remain 1; package version is 0.4.0. There are no automatic migrations.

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

For a new records-capable database (run with `PYTHONPATH=src`):

```python
from episodic_memory import EventInput, RecordInput, RecordStore, SourceRef

with RecordStore("records.db") as store:
    store.create_project("example", "synthetic:example")
    store.create_episode("example", "first")
    event = store.append_events(
        "example", "first", [EventInput("source-1", "instruction", "Do not exceed 250 ms.")]
    ).events[0]
    store.put_records("example", [RecordInput(
        "timeout", "requirement", event.payload, (SourceRef(event.event_id),), polarity="negated"
    )])
    matches = store.retrieve("example", "250")
    assert matches[0].record.text == "Do not exceed 250 ms."
```

Record IDs are insert-only: repeating `put_records` with the same ID raises InvalidInput. Each record requires same-project source events; optional spans use Unicode code-point `[start,end)` offsets. Retrieval uses literal terms, BM25 and stable ID ties; default limits are 1024 query bytes and 50 results. Provisional and revision-stale evidence are excluded unless explicitly requested; superseded records are always excluded from retrieval. Polarity is caller metadata, never inferred truth.

Existing version-1 databases are rejected by RecordStore rather than silently upgraded. Use the explicit `upgrade_to_records(path)` procedure only with all application connections closed, preferably on a SQLite backup copy when preserving the original. See [architecture](docs/ARCHITECTURE.md) for the safe procedure and version compatibility. `Store` remains version-1-only. Controlled local retrieval measurements can be reproduced with `PYTHONPATH=src python3 tests/measure_retrieval.py`; they are not production-scale benchmarks.

Context assembly uses the existing open RecordStore without a schema upgrade:

```python
from episodic_memory import ContextAssembler, RecordStore

with RecordStore("records.db") as store:
    bundle = ContextAssembler(store).assemble_context(
        "example", "250", mandatory_ids=["timeout"], byte_budget=32768,
    )
    assert bundle.serialized_bytes == len(bundle.payload)
```

`payload` is version-1 UTF-8 JSON containing untrusted memory data, exact record wording and metadata. It is not a system prompt. The only assembly policy, `current-v1`, excludes superseded, provisional and revision-stale records; pinning one raises `IneligibleRecord`. Missing and foreign pins fail explicitly. Pin every required side of a known conflict: all must fit or `RequiredContextOverflow` reports required/provided bytes without a usable partial bundle. No contradiction detector is provided.

Mandatory IDs are deduplicated and sorted (50 distinct / 100 input references maximum). Additional candidates follow existing scoped FTS ranking, up to the store's configured result cap. Whole records fit or appear in the serialized omissions list with reason `byte_budget`. Omissions describe considered candidates only, not records beyond the retrieval cap. The 32768-byte default can be explicitly raised; no numeric maximum is imposed. Exact bytes include all wrappers and omission metadata, and are not model-token estimates. Reproduce local assembly measurements with `PYTHONPATH=src python3 tests/measure_context.py`.

CheckpointStore inherits event, record and retrieval APIs and works with ContextAssembler. New paths initialize schema 3. Existing schema-2 files need explicit `upgrade_to_checkpoints(path)` with all application connections closed; prefer upgrading a SQLite backup copy. Version-1 files require `upgrade_to_records` and then `upgrade_to_checkpoints`, both explicit. Earlier Store/RecordStore still reject schema 3.

For the records example above, after closing its RecordStore:

```python
from episodic_memory import CheckpointStore, upgrade_to_checkpoints

upgrade_to_checkpoints("records.db")
with CheckpointStore("records.db") as store:
    saved = store.checkpoint(
        "example", "first", "cp-1", expected_generation=0, expected_last_sequence=1,
        record_ids=["timeout"], pending_steps=["verify timeout"],
        caller_state={"next": "apply"}, repository_fingerprint="rev-1",
    )
    recovered = store.resume("example", "first", "rev-1")
    assert recovered.checkpoint == saved
```

Checkpoints append generations atomically. Identical ID retries return the original generation; changed fields conflict. Combined JSON continuation state is capped at 65536 bytes, selected records at 50 distinct IDs. Resume validates the latest checkpoint and current references; stale/corrupt state fails explicitly with no silent fallback. Later events arrive in pages of at most 100; follow `next_cursor` until None, using the same project/episode/fingerprint. Pages share a fixed replay upper bound; a newer checkpoint between pages raises GenerationConflict.

SHA-256 detects tested accidental changes but does not authenticate the database or restore deleted history. Caller fingerprints are opaque comparisons, not a filesystem snapshot. Recovery does not restore external files or make tool actions exactly once. See [architecture](docs/ARCHITECTURE.md) for format/limits and [P1D_REPORT.md](docs/P1D_REPORT.md) for actual process-kill evidence. Local checkpoint/resume measurements: `PYTHONPATH=src python3 tests/measure_checkpoints.py`.

The offline harness is a separate package, `episodic_bench`, with no added dependencies. See the [benchmark specification](docs/P2A_BENCHMARK_SPEC.md), [metrics](docs/P2A_ORACLE_AND_METRICS.md) and [baseline definitions](docs/P2A_BASELINES.md). To run a small development smoke check from this repository without installing:

```sh
mkdir -p .local/p2a-example
PYTHONPATH=src python3 -m episodic_bench generate --out .local/p2a-example/manifest.json
PYTHONPATH=src python3 -m episodic_bench validate --manifest .local/p2a-example/manifest.json
PYTHONPATH=src python3 -m episodic_bench run --manifest .local/p2a-example/manifest.json --out .local/p2a-example/smoke --cases negation-8 --baselines B0,B1,B2,B3
PYTHONPATH=src python3 -m episodic_bench score --manifest .local/p2a-example/manifest.json --results .local/p2a-example/smoke/results.json --out .local/p2a-example/rescore.json
```

Choose a fresh output path for every run. The runner exports JSON, CSV, a Markdown summary, separate latency observations and a completion hash manifest. It rejects held-out cases, unapproved configurations, changed frozen content and silent output overwrites. Null evidence metrics remain undefined; agent task success is always NOT_MEASURED. No full comparative campaign is performed by these commands.

The P2B extension uses `python -m episodic_bench.campaign audit|run|verify --manifest PATH --out DIRECTORY`. Audit needs no output directory; run requires a new directory and verify requires a completed run. It accepts only the existing frozen 32-case dataset, all four baselines, two repetitions and seed 0. The [campaign registration](benchmarks/p2b_campaign.json) binds its code and analysis plan before held-out execution.
