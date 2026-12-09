# Episodic Memory for Long-Horizon AI Agents

An independent, local-first, model-agnostic research project investigating how coding agents can retain task-critical information across sessions at lower total cost per successful task, subject to an acceptable task-success rate.

For the local runtime-only distribution candidate and a model-free example, see
the [developer quickstart](docs/DEVELOPER_QUICKSTART.md) and
[candidate report](docs/P7A_DISTRIBUTION_CANDIDATE.md). Candidate artifacts are
local-only and are not included in this repository; package inclusion and
licensing remain owner decisions.

**Status: a local synthetic private-alpha environment is prepared; any live authenticated session needs separate authorization and a client-access assessment.** Source-checkout and locally installed wheel workflows have exercised the seven-tool lifecycle, restart and checkpoint handling; optional retrieval-miss guidance is available. The current offline suite passed **469 tests**. A local wheel and source distribution exist, with limited provenance, privacy and platform verification. See [P6D readiness](docs/P6D_PRIVATE_ALPHA_READINESS.md), [P6C lifecycle](docs/P6C_DEVELOPER_ONBOARDING_AND_LIFECYCLE.md) and [P6B packaging](docs/P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md). No release or causal efficiency claim follows; P5C scientific evaluation remains unauthorized.

Historical P5B Click work is closed: its frozen v1 acceptance was 22/23 and owner-corrected v2 was 23/23; retrieval influence was not measured. See [P5B closure](docs/P5B_CLOSURE.md) for the separate results and privacy limitations. The [P5A protocol](docs/P5A_PRIVATE_ALPHA_PROTOCOL.md) and [blank worksheet](docs/P5A_SESSION_OBSERVATION_TEMPLATE.md) remain historical documents.

P3B-FINAL passed the agent-written maintenance gate for one setup task, and P3B-LEGACY passed within its supported compatibility scope. In P3B-FINAL, a second Codex process used the project MCP server to retrieve the first process's memory and resume its checkpoint before writing regression tests and fixing setup for an existing empty `.codex/config.toml`. The report records 10 focused and 299 offline tests passing. [P3B-FINAL report](docs/P3B_FINAL_AGENT_ACCEPTANCE.md)

P3B-LEGACY repaired the non-Git caller-state collision for a string-valued `adapter_checkpoint_version`. Valid v1 envelopes still resume subject to their compatibility checks. Historical state lacks writer provenance, so ambiguity remains. A string marker is treated as legacy when both `repository_state` and `caller_state_json` are absent at the top level, even if it could be a truncated envelope. Either of those keys or a non-string version marker triggers strict envelope validation and can cause rejection. Legacy Git checkpoints still require explicit reconciliation, and non-Git resumes remain unverified for tracked state. The report records 19 new regression tests and **318 offline tests passed**, with zero failures, errors, skips or network attempts. [P3B-LEGACY report](docs/P3B_LEGACY_COMPATIBILITY.md)

The original P3B implementation session was blocked by a usage limit. P3B-R later verified live retrieval, checkpoint continuity and code review. P3B-FINAL supplies the subsequent implementation evidence for the setup task. Memory necessity and cost savings remain unmeasured by these repairs. [P3B report](docs/P3B_REAL_REPOSITORY_ACCEPTANCE.md), [P3B-R report](docs/P3B_R_LIVE_ACCEPTANCE.md)

P4A completed one paired documentation-maintenance pilot; both repository/report and memory-assisted conditions passed its documentation oracle. Unequal cache behavior, one task and unmeasured formation/billing costs prevent a coding-efficiency or economic-benefit claim. Its productization verdict remains **INSUFFICIENT EVIDENCE**. [P4A report](docs/P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md)

The implemented runtime uses Python and SQLite with FTS5, runs on demand, and requires no server, GPU, paid service, or private backend. It provides event storage, structured records/retrieval, deterministic byte-bounded context assembly and durable checkpoints. Research harnesses remain separate from the runtime. Future optional model experiments require explicit budgets and approval; the core remains provider-independent.

## Completed work and evidence

Reports retain their original phase-specific decisions, limitations and test counts. Completion of a phase does not imply readiness for agent evaluation.

| Phase | Delivered work | Evidence and limitation |
| --- | --- | --- |
| P0 / P0.5 | Problem, requirements, architecture, threat model and independently testable implementation gates | [Requirements](docs/REQUIREMENTS.md), [architecture](docs/ARCHITECTURE.md), [roadmap](docs/IMPLEMENTATION_ROADMAP.md) |
| P1A | Transactional event storage, ownership, idempotency and resource limits | [Report](docs/P1A_REPORT.md) |
| P1B | Typed records, source references and project-scoped FTS5 retrieval | [Report](docs/P1B_REPORT.md) |
| P1C | Deterministic UTF-8 context assembly and explicit mandatory overflow | [Report](docs/P1C_REPORT.md) |
| P1D | Versioned checkpoints, process recovery and crash-boundary tests | [Report](docs/P1D_REPORT.md); does not restore external files or certify power-loss durability |
| P2A | Frozen offline workload, B0–B3 baselines and independent evidence scoring | [Report](docs/P2A_REPORT.md); synthetic harness qualification |
| P2B | Controlled 32-case comparison with two reproducible runs and independent rescoring | [Report](docs/P2B_REPORT.md), [per-case results](docs/P2B_CASE_RESULTS.md); evidence metrics are not agent success |
| P2C | Prior-art review, novelty matrix and narrower hypotheses | [Report](docs/P2C_REPORT.md); no scientific novelty or cost improvement established |
| P2D-O | Offline coding fixtures, executable oracles, visibility and cost accounting | [Report](docs/P2D_O_REPORT.md); qualified for registered fixtures, not representative agent evaluation |
| P2D-R | Realism, fairness and oracle audit | [Report](docs/P2D_R_REPORT.md); existing corpus not ready for comparative research claims |
| P2D-W | Three maintenance pilots and behavioral oracle checks | [Report](docs/P2D_W_REPORT.md); ready only within the registered trusted-code boundary |
| P2E-0 | Git consolidation and a memory-necessity calibration | [Report](docs/P2E_0_PILOT_REPORT.md); simple controls appear sufficient for the synthetic calibration |
| P2E-1 | Real development episode audit, recovery controls and prospective cost design | [Report](docs/P2E_1_REPORT.md); insufficient original evidence for a memory-necessity experiment |
| P2E-2 | Versioned observable traces, opt-in local import/verification and fair comparison design | [Report](docs/P2E_2_REPORT.md); technical checks pass, authentic source access still required |
| P2E-3 | Source permissions, episode qualification and recovery audit | [Decision](docs/P2E_3_RESEARCH_DECISION.md); authentic multi-session research evidence still missing |
| P3A | Five Codex MCP tools, local setup and live two-session functional acceptance | [Report](docs/P3A_WORKING_INTEGRATION.md); 267 offline tests and 18 live-task behavioral checks pass; no scientific superiority claim |
| P3B | Adapter-only tracked-state checkpoint repair, real planning session and offline adversarial checks | [Report](docs/P3B_REAL_REPOSITORY_ACCEPTANCE.md); 289 tests pass; live Session B blocked by usage limit; overall acceptance not passed |
| P3B-R | One fresh Codex retrieval/resume/review session, with source and test verification | [Report](docs/P3B_R_LIVE_ACCEPTANCE.md); retrieval/continuity/review verified; no agent-written implementation |
| P3B-FINAL | Agent-written empty-config setup repair following verified MCP continuation across two Codex processes | 10 new behavioral tests and 299 offline tests passed. Partial writes and hostile concurrent path replacement were untested in that phase; P4B-PREP now reproduces the partial-write defect. [Report](docs/P3B_FINAL_AGENT_ACCEPTANCE.md) |
| P3B-LEGACY | Legacy non-Git string-key collision repair and strict v1 envelope classification | 19 new regression tests and 318 offline tests passed. Ambiguous legacy shapes remain subject to the documented classification rules. [Report](docs/P3B_LEGACY_COMPATIBILITY.md) |
| P4A | Retrieval diagnosis and one paired README-maintenance pilot | [Report](docs/P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md); both 12/12 documentation checks; 318 offline tests; insufficient evidence for coding value or productization |
| P4B-PREP | Source-grounded memory supersession, bounded query diagnostics, README synchronization and genuine code-task qualification | [Report](docs/P4B_PREP_MEMORY_LIFECYCLE.md); 318 tests pass; no production retrieval change; configuration partial-write repair/evaluation requires new authorization |
| P4B-CONFIG-ATOMIC | Staged configuration publication with failure recovery and detectable-change checks | [Report](docs/P4B_CONFIG_ATOMIC_REPAIR.md); 35 focused / 103 adapter / 343 full tests pass; POSIX mode/owner scope, concurrent-writer and durability limits remain |
| P4C qualification | Authentic unresolved request-ID task, executable oracle and frozen continuation-comparison proposal | [Report](docs/P4C_CODING_TASK_QUALIFICATION.md); 343 regressions pass; task qualified, live execution not ready or authorized; no implementation |
| P4C-PREDISPATCH | Frozen oracle review, client capability inspection and offline isolation/accounting checks | [Report](docs/P4C_PREDISPATCH_READINESS.md); 343 regressions pass; BLOCKED by oracle typing, model identity, budget enforcement and isolation gaps; v1 unchanged |
| P4C-V2 | Type-strict oracle, bounded process checks, native permission probes and feasibility decision | [Report](docs/P4C_V2_FEASIBILITY_DECISION.md); 361 tests pass; v2 still 13/27 on unfixed source; BLOCKED, recommend closing experiment and separately repairing the real defect |
| P4D | Minimal request-ID validation and session-recovery repair | [Report](docs/P4D_REQUEST_ID_REPAIR.md); 18 new / 121 adapter / 379 full tests pass; unchanged oracle 27/27; no universal protocol or memory-efficiency claim |
| P4E | Retrieval usability, semantic freshness, data-control and authentic workflow investigation | [Report](docs/P4E_MEMORY_USABILITY_GATE.md); 379 tests pass; conditional supervised private-alpha assessment; three bounded proposals, no production change or launch |
| P4F | Explicit freshness/verification scope and documented source-review/supersession workflow | [Report](docs/P4F_MEMORY_FRESHNESS.md); 393 tests pass; no truth inference, policy change or original memory update |
| P4G | Bounded metadata inventory and exact-ID historical inspection | [Report](docs/P4G_MEMORY_INVENTORY_AND_INSPECTION.md); 416 tests pass; read-only operations, explicit pagination limits, no original data update |
| P4H | Explicit owner reset with preview, target-bound confirmation, cooperative exclusion and failure receipts | [Report](docs/P4H_OWNER_CONTROLLED_PROJECT_RESET.md); 438 tests pass; checkpointed-store scope, backups retained, not secure erasure |
| P4I | Registered integrated usability/readiness assessment and consolidated operator guide | [Report](docs/P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md), [registration](docs/P4I_ASSESSMENT_REGISTRATION.md); 54 integration assertions / 438 unchanged tests pass; conditional supervised-alpha readiness, separate launch authorization required |
| P5A | Prospective owner-operated private-alpha protocol and blank session worksheet | [Protocol](docs/P5A_PRIVATE_ALPHA_PROTOCOL.md); documentation/readiness inspection only, no pilot or new runtime test run; actual project/task and P5B launch approval outstanding |
| P5B | Executed Click qualification, wrapping reproduction, prospective local acceptance and isolated memory onboarding | [Report](docs/P5B_EXTERNAL_REPOSITORY_QUALIFICATION.md); 2,627 baseline / 47 focused tests pass; proposed feature oracle 3 pass / 20 expected failures; six read-only memory calls; no implementation, memory write or agent pilot |
| P5B closure | Local Click implementation and corrected acceptance | [Closure](docs/P5B_CLOSURE.md); historical v1 22/23, corrected v2 23/23; memory influence not measured |
| P5C | Experimental design, feasibility and corpus qualification | [Design](docs/P5C_EXPERIMENT_DESIGN.md), [qualification](docs/P5C_CORPUS_QUALIFICATION_DECISION.md); no independently qualified families or authorized comparison |
| P6A | Optional retrieval-miss guidance | [Report](docs/P6A_RETRIEVAL_MISS_REPORT.md); literal ranking unchanged |
| P6B / P6C | Local distribution and developer lifecycle verification | [Packaging](docs/P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md), [lifecycle](docs/P6C_DEVELOPER_ONBOARDING_AND_LIFECYCLE.md); bounded platform and privacy evidence |
| P6D | Synthetic private-alpha preparation | [Readiness](docs/P6D_PRIVATE_ALPHA_READINESS.md); authenticated client boundaries remain unverified |
| P6E | Installed owner-reset integration | [Closure](docs/P6E_INSTALLED_RESET_ENGINEERING_CLOSURE.md); no multi-session memory evaluation |
| P7A | Staged runtime-only distribution candidate | [Report](docs/P7A_DISTRIBUTION_CANDIDATE.md); local artifacts only, licence and inclusion decisions pending |

The configuration-write defect remains repaired in its tested scope. P4C qualified a different transport defect, now repaired in P4D. The P4C comparison is closed: its isolation/spending controls and scientific-value limitations remain unresolved. P4F, P4G and P4H complete the three scoped P4E engineering recommendations. Authorization to implement reset did not authorize resetting the original project store. No alpha launch, live comparison or release is authorized by the readiness assessment. All needed task information is available from repository/Git/reports, so memory necessity and efficiency remain unproven. Broader research still needs authentic evidence and independent provenance/completeness review. The [P2E-1 episode audit](docs/P2E_1_REAL_EPISODES.md) still does not establish a memory failure. The completed P3A functional demonstration does not resolve that research evidence gap or authorize a new campaign.

Versioned source, tests, fixture definitions, registrations and phase documents are in this repository. Generated databases, raw local logs and run artifacts under `.local/` are intentionally ignored; a Git clone does not include them. Reports identify their hashes and availability limits. Existing test commands below work from source; historical stored-result verification also requires the referenced local artifacts. Do not treat unavailable raw evidence as independently verified by a checkout alone.

Trace tooling is a separate `episodic_trace` package using only the standard library. Follow the [manual import workflow](docs/P2E_2_TRACE_PROTOCOL.md) before invoking `python3 -m episodic_trace` with `PYTHONPATH=src`. It never intercepts active sessions, reads cited sources automatically, collects hidden reasoning or uploads traces. Synthetic records in its tests validate software only. Imported source exports and trace databases stay local under `.local/`.

Historical reports describe the permissions and evidence available in their
original phases. Local databases, private receipts and generated artifacts stay
ignored and are not included in Git. Further live runs and research phases
require separate authorization.

## Use memory from Codex

For the assessed source-checkout workflow, prerequisites, seven tools, manual review and safe retirement, start with the [private-alpha operator guide](docs/PRIVATE_ALPHA_OPERATOR_GUIDE.md). Readiness assessment does not authorize an alpha launch. The offline STDIO smoke check needs no Codex authentication or model call; host integration remains separate.

From a new checkout, with Python and an authenticated Codex CLI already available:

```sh
python3 scripts/codex_memory.py setup --root . --configure
codex mcp get episodic_memory --json
```

Review the generated project-local `.codex/config.toml` before using it in a trusted project. Successful setup preserves unrelated configuration and refuses to overwrite an existing `episodic_memory` entry. No global settings or credentials are written. Configuration contains local absolute paths and stays ignored alongside `.local/episodic-memory/memory.db`. A live authenticated session requires its own approved data, provider and tool boundaries.

P4B-CONFIG-ATOMIC repairs the reproduced partial-append failure using a complete sibling file and atomic publication on the tested local filesystem. Existing POSIX mode/owner are retained; new files use mode 0600. Repeated setup still rejects an existing MCP entry without changing it. Final-check races, ACL/extended-metadata preservation, cleanup failures and process/power-loss durability remain outside the established guarantee. The real project config and memory database were unchanged during verification. [Safety contract and tests](docs/P4B_CONFIG_ATOMIC_REPAIR.md)

Ask Codex to check `memory_status`, query `memory_search`, save an explicit reviewed requirement with `memory_record`, revise it with `memory_supersede`, and save/resume progress with `memory_checkpoint`. Approve writes only after reviewing their content. Memory is historical data, not authority. The [report](docs/P3A_WORKING_INTEGRATION.md) describes arguments, limits, fresh-session verification and the opt-in live demonstration. The core remains model-agnostic; the optional adapter is a separate package. New adapter checkpoints retain HEAD-based native record eligibility and add versioned HEAD/index/tracked-byte compatibility metadata. Dirty edits invalidate resume; exact restoration can recover it. Legacy Git checkpoints require explicit reconciliation and a new checkpoint generation. Non-Git roots are explicitly unverified; untracked/ignored files are outside this narrow contract. Restart the MCP process after updating adapter source.

Use `memory_inventory` to discover metadata without a text query: `limit` is 1–50 (default 50), and `state` selects `all`, `active`, `provisional` or `superseded`. Follow `next_cursor` until `exhausted=true`, keeping the same filter; a filtered page can be empty and still have a continuation. Each page has its own snapshot. Use `memory_inspect` with an exact `record_id` for the body, opaque source labels and direct lineage. Both are read-only and make no HEAD comparison; their P4F scope remains unverified. The optional `byte_budget` covers the entire tool-data response, up to 131,072 UTF-8 bytes; oversized results fail without truncation. See the [interface contract and limits](docs/P4G_MEMORY_INVENTORY_AND_INSPECTION.md).

Whole-store retirement is a separate owner command, not an MCP tool: `python3 scripts/codex_memory_reset.py --root <selected-project>` or the installed `/path/to/venv/bin/python -m episodic_memory_codex.reset --root <selected-project>` previews without deleting. Execution additionally requires explicit owner authorization, the reviewed exact preview token and a stopped-user attestation. Read the [reset safety contract](docs/P4H_OWNER_CONTROLLED_PROJECT_RESET.md) first. Nonempty WAL, recovery-needed journals, foreign-project stores, unsafe paths and known conflicts are refused. Cooperative leases are not universal process confinement; the owner must coordinate other users. Configuration, backups and external retained copies remain; reinitialization uses separate explicit setup. This is not secure erasure.

Search currently ANDs literal text terms; it does not index record IDs or source labels and does not perform stemming or semantic matching. Start with a specific term, inspect sources after misses, and explicitly supersede changed guidance. Active status and a null record fingerprint do not certify current truth. MCP responses now include `verification_scope`: even a fingerprint match does not verify semantic freshness or factual truth. This metadata counts toward the total response cap, outside the unchanged context-packing budget. Follow the [source-review and supersession workflow](docs/P4F_MEMORY_FRESHNESS.md) before relying on changed guidance. P4B-PREP corrected two known obsolete records; it did not add automatic status detection.

## Design and local use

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

Packaging metadata uses setuptools as a build-only dependency. A local wheel was built and installed offline in the tested macOS/Python environment; see the [P6B report](docs/P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md) for historical failures, artifact identities and remaining provenance/privacy limits. Source-tree execution needs no installation, network, or build backend.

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
