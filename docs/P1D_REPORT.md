# P1D — durable checkpoints and process recovery

Date: 2026-11-18. **P1D gate PASSED locally; READY for a separately authorized offline benchmark phase.** No benchmark phase, agent, model integration or paid experiment was started. These results establish the tested storage/recovery behaviors only, not general task success, cost reduction or power-loss safety.

## Baseline and files

Started on `master`, tracking `origin/master`, with the P1B/P1C work already uncommitted and P1A commit `2237883` as HEAD. Ran the complete unchanged baseline before editing: **101 passed in 0.783s, zero network audit attempts**. All earlier tests/helpers/measurement scripts were hashed before changes and remain byte-identical; D05 now checks those captured hashes. No earlier test was weakened. No commit, push, package installation or network operation was performed. A diff against HEAD includes earlier passes as well as P1D.

Added:

- [checkpoint_types.py](../src/episodic_memory/checkpoint_types.py): bounded state validation, canonical serialization, immutable checkpoint/replay values.
- [_checkpoint_database.py](../src/episodic_memory/_checkpoint_database.py): schema-3 DDL, validation, creation and explicit migration.
- [checkpoints.py](../src/episodic_memory/checkpoints.py): checkpoint transactions, retry identity, verified resume, bounded replay and integrity scans.
- [checkpoint_support.py](../tests/checkpoint_support.py), [test_checkpoints.py](../tests/test_checkpoints.py): synthetic fixtures and D01/D02 tests.
- [checkpoint_worker.py](../tests/checkpoint_worker.py), [test_checkpoint_processes.py](../tests/test_checkpoint_processes.py): synchronized process kills, competing writers and full D04 scenario.
- [test_checkpoint_offline.py](../tests/test_checkpoint_offline.py): D05 payload hygiene, thread confinement and prior-file hashes.
- [measure_checkpoints.py](../tests/measure_checkpoints.py): bounded local engineering measurements.
- [P1D_REPORT.md](P1D_REPORT.md): this report.

Changed: [errors.py](../src/episodic_memory/errors.py), [__init__.py](../src/episodic_memory/__init__.py), [pyproject.toml](../pyproject.toml), [AGENTS.md](../AGENTS.md), [README.md](../README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [REQUIREMENTS.md](REQUIREMENTS.md), [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md), [THREAT_AND_FAILURE_MODEL.md](THREAT_AND_FAILURE_MODEL.md), [BENCHMARK_PROTOCOL.md](BENCHMARK_PROTOCOL.md). Package version is 0.4.0. Earlier production modules and phase reports were not edited in this pass. A temporary local baseline-hash file was removed after embedding its values in D05.

## Schema, compatibility and public APIs

`CheckpointStore` extends RecordStore using schema 3. It inherits event and record APIs and can be passed to ContextAssembler. Original Store and RecordStore still require schemas 1 and 2, respectively. Their interfaces, schema validation and tests remain unchanged. Opening never upgrades an existing database.

Schema 3 adds two tables; the exact DDL is linked above and specified in [architecture](ARCHITECTURE.md):

| Table | Content and constraints |
| --- | --- |
| checkpoints | Project/episode/checkpoint ID primary key; unique project/episode/generation; positive generation; nonnegative last_sequence; fingerprint; format_version; canonical state_json; reference count 0..50; boundary event ID/hash; payload hash. Composite episode and same-project event FKs, restricted deletion, byte/type/hash-shape checks. |
| checkpoint_records | One row per selected record; project/episode/checkpoint/record primary key; composite FKs to checkpoint and same-project record. |

`upgrade_to_checkpoints(path, config=None)` accepts only an existing canonical schema-2 file. Callers close all application clients first, preferably make a SQLite backup copy, then explicitly upgrade that copy. Validation precedes journal changes; the write transaction revalidates schema/index, creates both tables, changes user_version to 3 and validates the resulting structure. All tested DDL/version/COMMIT failures roll back the additions and preserve prior records/events. Migration does not rewrite any source/record row. No downgrade or automatic migration exists. Version 1 requires two explicit calls: upgrade_to_records, then upgrade_to_checkpoints. Locks cannot prove that idle external clients were closed.

```python
store.checkpoint(
    project_id, episode_id, checkpoint_id, *,
    expected_generation, expected_last_sequence,
    record_ids, pending_steps, caller_state, repository_fingerprint,
)
store.resume(project_id, episode_id, current_fingerprint, *, limit=100, cursor=None)
store.check_integrity()
```

Checkpoint IDs are episode-scoped caller retry identities. Generations start at 1, increase by one and never overwrite earlier API-created rows. BEGIN IMMEDIATE covers latest-generation validation, exact live episode-head comparison, selected-record eligibility, boundary anchoring and all header/reference inserts. Existing identical canonical caller fields return their original generation before today's generation/head/eligibility checks; different fields under the same ID raise IdempotencyConflict. Historical acknowledgement is deliberately separate from present resumability.

New checkpoints require active same-project records whose fingerprint is null (caller-declared durable) or equals the checkpoint fingerprint. Cross-episode references within the project are allowed. Missing/foreign/ineligible references fail explicitly. A checkpoint after a stale one can select reconciled records in a new generation; the stale historical generation remains stored.

`Checkpoint` is frozen and includes identity, generation, boundary, selected IDs, canonical state_json, repository fingerprint, format_version and SHA-256 payload_hash. `payload` gives canonical unsigned envelope bytes. `pending_steps` returns an immutable tuple; `caller_state` returns a fresh dict, so caller mutation does not mutate the saved value. All source wording/Unicode values round-trip; JSON key order is canonical, not preserved insertion order.

Resume validates the latest committed checkpoint in one read snapshot with its current references, boundary anchor and replay page. It returns `ResumeResult(checkpoint, records, events, replay_until_sequence, next_cursor)`. Corrupt, unsupported or stale latest state fails explicitly; there is no fallback to older history. The first page fixes an event upper boundary. Follow the returned ResumeCursor for at most 100 events per page until None. Each page is a new consistent snapshot, with fixed upper boundary and current eligibility checks. New event appends wait for a new resume sweep; a new checkpoint between pages yields GenerationConflict. Cursors are bounded caller-held coordinates, not signed capabilities, durable acknowledgements or exactly-once work tracking.

## Serialization, limits and failure contracts

Checkpoint format 1 uses strict UTF-8 JSON, sorted keys, compact separators, `ensure_ascii=False`, no newline and no NaN/Infinity. The complete unsigned envelope contains format_version, project_id, episode_id, checkpoint_id, generation, last_sequence, record_ids, continuation, repository_fingerprint, boundary_event_id and boundary_payload_hash. Continuation contains pending_steps and caller_state. SHA-256 covers the entire canonical envelope, including ownership, generation, selected IDs, state and event anchor; the digest itself is stored separately. Reference-row count, canonical state representation, hash and anchor are validated on read.

| Resource | Fixed limit / behavior |
| --- | --- |
| Combined continuation JSON | 65536 UTF-8 bytes including wrappers/escaping. |
| Unsigned checkpoint envelope | 98304 UTF-8 bytes; independently guarded. |
| Selected IDs | 50 distinct, 100 raw references; validated, deduplicated and BINARY sorted. |
| Pending steps | Up to 100 strings; list/tuple input. |
| State structure | Dict root; JSON dict/list/string/null/bool, signed-64-bit integers, finite floats; max depth 16 and 4096 nodes including keys. No cycles, arbitrary objects, nested tuples, pickle or code execution. |
| Fingerprint | Required nonempty opaque string, at most 256 UTF-8 bytes. |
| Generations/sequences | SQLite signed-64-bit range; generation positive, boundary nonnegative; bool rejected as integer. No wraparound. |
| Replay | Default/max 100 events per call; configurable per request 1..100, explicit cursor. |
| Earlier limits | 65536 event bytes, 100 ingestion batch, 1024 query bytes, 50 search results, default context 32768 bytes, busy timeout default 3000 ms. |

These are request/serialization bounds, not a total database or process-memory quota. History is retained indefinitely in this pass. Each replay may also hydrate up to 50 records and their bounded sources; full schema/index/integrity scans scale with stored history. There is no hard query/transaction wall-clock deadline.

| Condition | Typed outcome |
| --- | --- |
| No checkpoint in known episode | CheckpointMissing |
| Unsupported serialization/schema | SchemaIncompatible |
| Repository mismatch; selected record later superseded/provisional/revision-stale | StaleCheckpoint |
| New-write generation mismatch; changed generation during replay | GenerationConflict |
| New-write boundary differs from live committed episode head | SequenceConflict |
| Reused checkpoint ID with changed canonical fields | IdempotencyConflict |
| New-write missing/foreign/ineligible record | InvalidInput / ProjectMismatch / IneligibleRecord |
| Malformed input / excessive state, steps, references or structure | InvalidInput / BudgetExceeded |
| Corrupt state/hash, missing stored references, event anchor mismatch, generation/replay gap | StorageCorrupt |
| SQLite contention / other I/O or full-disk failure | StorageBusy / StorageFailure |

Error messages never include continuation text or raw SQLite diagnostics. Normal caller arguments are validated before transaction mutation. Resume does not restore external filesystem changes, execute pending steps or assert that a source is true.

## Verification commands and results

Commands run from the repository root without installing anything:

```sh
git status --short --branch
PYTHONPATH=src python3 tests/run_offline.py
python3 -m compileall -q src tests
PYTHONPATH=src python3 -c "import episodic_memory as m; from episodic_memory._database import capabilities; print('package',m.__version__); print('Python/SQLite/FTS5',capabilities()); print(m.RecordConfig())"
PYTHONPATH=src python3 tests/measure_checkpoints.py
git diff --check
git diff --stat
```

Final test runner output:

```text
Ran 133 tests in 1.339s
OK
Network audit attempts: 0
```

**133 passed; 0 failures, 0 errors, 0 skips**: 39 P1A + 36 P1B + 26 P1C + 32 P1D methods. Development runs of 120, 123, 128, 130 and 132 tests also passed as new coverage was added. No baseline failure was found. Subtests exercise additional boundaries/interleavings beyond the method count. Original tests remain byte-identical, verified by captured SHA-256 digests in D05; the earlier B06 check also compares P1A files against commit 2237883.

Compilation and tracked-diff whitespace checks exited 0 with no diagnostics. Capability output:

```text
package 0.4.0
Python/SQLite/FTS5 ('3.14.5', '3.53.4')
RecordConfig(max_event_bytes=65536, max_batch_events=100, busy_timeout_ms=3000, max_query_bytes=1024, max_results=50)
```

FTS5 is exercised by the capability probe, not assumed from a version string. Existing tests still run against their original Store/RecordStore APIs; this does not claim all earlier fault cases were independently parameterized over schema 3. D01/D04 additionally exercise source events, records, retrieval and context assembly through CheckpointStore.

## Requirements-to-tests matrix

| Gate / requirement | Test class | Passed methods | Observed scope |
| --- | --- | --- | --- |
| D01 / F05, N03, N07, N08 | D01Storage, test_checkpoints.py | 13 | Independent canonical envelope/hash expectation; schema/ownership/FK/generation constraints, same checkpoint ID across projects and foreign-episode rejection; checkpoint retry identity after later commits and supersession; expected-generation/head errors; empty episode; missing/foreign/stale/provisional records; 0/1/50/51 references plus raw cap; 65535/65536/65537 state bytes; exact Unicode/control values; 100/101 steps; exact depth/node boundaries; invalid objects/numbers/Unicode; backup-copy upgrade preservation; rejected silent/version-1/foreign/unknown migration; failed migration and fresh initialization rollback. |
| D02 / F05, N03, N05, N07 | D02Resume, test_checkpoints.py | 13 | Missing checkpoint; immutable exact state; 205 later events over three pages with fixed bound despite new append; cursor ownership/range/generation errors; stale fingerprint/references; corrupt latest and no fallback; incompatible format; missing child/reference/generation; event hash and replay gaps; snapshot writer interleaving; IO/FULL/interrupt/COMMIT rollback; busy/read faults; checkpoint versus event writer; rollback failure and successful reopen. |
| D03 / F05, N03 | D03Processes, test_checkpoint_processes.py | 2 | Five actual process-kill boundaries and retry; three two-process writer modes (different IDs, identical ID+fields, same ID+conflicting fields). |
| D04 / F01..F06, F08 | D04Scenario, test_checkpoint_processes.py | 1 | Complete documented scenario across two fresh network-denied processes: prior constraint, distractors, exact replay, numeric supersession, same-ID project isolation, checkpoint/restart/later event, exact context/overflow and negative continuity cases. |
| D05 / N02, N04, N06, N07, N09, N10 | D05Offline, test_checkpoint_offline.py | 3 | No payload logs/exception disclosure; thread confinement and closed-store error; byte preservation of all prior test/helpers. Full offline runner and child audit hooks cover new paths; reporting and structural checks supplement this class. |
| A01–A08 / earlier requirements | Original classes | 39 | All earlier capability/storage/idempotency/transaction/failure/offline tests. |
| B01–B06 / earlier requirements | Original classes | 36 | All earlier records/source/FTS/migration/eligibility/offline tests. |
| C01–C04 / earlier requirements | Original classes | 26 | All earlier byte budgets/ordering/overflow/isolation/snapshot/offline tests. |

## Crash, concurrency and failure evidence

Crash workers use a test-only SQLite connection subclass, armed **after** startup, to signal the exact SQL boundary through stdout and then block on stdin. The parent waits with a bounded selector, kills the worker, checks abnormal termination and opens a new connection. No timing-based sleep guesses or runtime crash hooks are used. Each stage starts from an independent SQLite backup of generation 1.

| Kill boundary | Observed committed generation after reopen |
| --- | --- |
| Before BEGIN IMMEDIATE | 1, exact original state |
| After header INSERT, before reference INSERT | 1, exact original state |
| After reference INSERT, before COMMIT | 1, exact original state |
| Immediately before COMMIT | 1, exact original state |
| Immediately after real COMMIT, before response | 2, full new state |

Every case then retries cp2, gets generation 2, retries identically without adding another generation, rejects changed state under that ID, and checks exactly two checkpoint rows/two reference rows and integrity. Post-COMMIT recovery therefore covers lost-response ambiguity. These are five synchronized local process terminations, not an exhaustive durability proof.

Two fresh writer processes are each opened and waiting before the parent releases both. Different IDs with expected generation 1 yield exactly one `ok:2` and one `generation-conflict`. Identical IDs/fields yield two `ok:2` responses but only one new generation. Same ID with different state yields one `ok:2` and one `idempotency-conflict`. No writer silently overwrites another generation.

Injected SQLITE_IOERR/SQLITE_FULL/KeyboardInterrupt at header insertion, reference insertion and COMMIT preserve the previous checkpoint and remove partial rows. These are simulated storage failures, distinguished from actual held-lock contention and actual process termination. An injected rollback failure closes the connection; reopen still returns the original checkpoint. Migration fault injection separately covers both table additions, user_version update and COMMIT. Generation holes, bad hashes, malformed JSON, incomplete references and later replay gaps fail closed in the tested fixtures.

## Local resource observations

Environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64, 10 logical CPUs. Marketing CPU model, physical RAM, filesystem type and storage medium were not verified; no hardware-specific performance assertion is made. Required WAL/FULL/FK/busy settings use the earlier tested configuration. Background load was uncontrolled.

Four independent synthetic temporary databases. Each begins with one source event and 0/1/50 short records. Continuation JSON is exactly 1024/32768/65536 bytes using multibyte text. One excluded checkpoint warm-up, then 30 measured new generations per fixture. Each checkpoint timer covers validation, latest-state read/hash, record hydration, write transaction, references and COMMIT. Ingestion/setup is excluded. Afterward 0 or 100 short later events are appended; one resume warm-up, then 30 measured resume calls cover state/reference/event validation and returned values. Every result is asserted against expected size/generation or exact warm result. Total: 120 checkpoint and 120 resume samples.

Caches are warm from creation, writes and prior calls; no cold-start/restart latency measurement is claimed. p95 is nearest rank. Samples within a fixture are dependent, checkpoint history grows across samples, and no confidence interval or performance-improvement claim is inferred. All conditions are reported:

| State bytes / references / replay events | Envelope bytes | Checkpoint median / p95 ms | Resume median / p95 ms | Main DB growth for 30 generations | WAL snapshot bytes |
| --- | --- | --- | --- | --- | --- |
| 1024 / 0 / 0 | 1356 | 0.145 / 0.229 | 0.045 / 0.053 | 45056 | 457352 |
| 1024 / 1 / 100 | 1361 | 0.145 / 0.199 | 0.684 / 0.764 | 45056 | 704552 |
| 32768 / 50 / 0 | 33399 | 0.875 / 0.917 | 0.537 / 0.649 | 1101824 | 2163032 |
| 65536 / 50 / 100 | 66167 | 1.141 / 1.195 | 1.293 / 1.465 | 2084864 | 3151832 |

Main DB growth is measured after WAL checkpoint/truncate before and after the 30 generations, excluding initial setup/warm-up and later event appends. WAL size is the post-write snapshot, not peak disk usage. Script output reported zero network attempts. Peak process memory, cold caches, fsync/power-loss behavior, real-agent success, token usage and inference costs were not measured. No changes to production code followed these measurements.

## Security review, limitations and open issues

Reviewed new production code, schema, tests, worker and measurement scripts plus the existing tracked diff for SQL values, project scope, transaction ordering, fixed-size hydration, error content and unsafe state decoding. SQL values are bound parameters; schema identifiers are fixed. JSON state is never executed, unpickled, rendered as a system instruction or used as tool authority. No secret fixtures, network client, model call, background service, dependency or deployment was introduced. Caller redaction remains required before persistence.

Checksums detect the tested accidental mutations and missing pieces, but an owner can rewrite both content and hash, remove the latest generation, restore an old database copy, or alter referenced record text outside the API. There is no authenticated external generation anchor or complete event-history hash. Normal API generations are append-only; this is not tamper-proof storage. Source event checksums are not factual verification. Fingerprints do not measure or restore a working tree.

Resume does not silently accept stale memory; the caller must reconcile and explicitly create a new generation. Cursor tampering can skip caller work, because cursors are coordinates and not capabilities. Each page is snapshot-consistent, but pages are not one long-lived snapshot and current memory may become stale between them. External tool side effects are outside the database transaction; there is no exactly-once external execution or filesystem rollback.

Process kill is not OS crash or physical power loss. WAL/FULL settings cannot establish how every host filesystem, drive cache or power failure behaves. Only this local Python/SQLite/macOS build is observed; Python 3.12+ remains the target rather than a tested matrix. Exact schema matching can reject other SQLite builds. No wheel build, installation or external static type checker was run.

Remaining technical questions for later authorized work include generation retention/deletion with references, stronger integrity/authentication if the trust model changes, lifetime storage quotas, query cancellation, cross-platform durability tests and task-level benchmark oracles. Prior art remains explicitly unverified. No unresolved required P1D test failure remains.

## Contract finalization and deviations

The design had no schema-3 DDL or complete continuation-format specification. P1D finalizes it with two minimal ownership tables, canonical JSON, SHA-256 and a boundary-event anchor. State remains caller data; no audit/governance ledger or agent framework is added. Pending-step count, depth/node limits, raw-reference cap, signed integer rules and full-envelope ceiling make the previously stated byte/reference bounds enforceable without accepting unbounded object graphs.

CheckpointStore is a separate versioned extension, preserving all prior Store/RecordStore behavior and 101 tests. The earlier tests asserting no checkpoint/resume method on Store, RecordStore or ContextAssembler still mean exactly that; they do not assert absence on the new CheckpointStore.

“Last valid committed generation” means validate and return the latest committed generation or fail closed. Skipping a corrupt/stale newest generation would silently restore obsolete task state, so it is explicitly prohibited. Historical idempotent retry remains allowed but is not a successful resume. Replay paging is finalized with a fixed upper boundary and explicit generation guard; the API does not store replay progress or infer completed external steps.

## Gate and stop

**READY for separately approved offline benchmark work.** D01–D05 and the preserved P1A/P1B/P1C suite pass in the reported environment. This permits a readiness recommendation only: the next phase still needs explicit authorization and frozen workloads, success oracles, budgets and analysis. No benchmark campaign or paid experiment was started. Stop after P1D.

## Structural verification

Observed output: `PASS: 48 text files; 111 local links; 133 test methods; whitespace/fences/narrow secret scan; no leftover fixture directories`.

The supplementary check below validates all tracked/untracked nonignored text, local Markdown links, fences, whitespace, test-method declarations, narrow secret patterns, new-file diffs and fixture-directory cleanup. It does not certify absence of all possible secrets or bugs.

```sh
python3 - <<'PY'
import ast
from pathlib import Path
import re
import subprocess
files = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], text=True).splitlines()
links = 0
counts = {}
for name in files:
    p = Path(name)
    assert p.suffix in {'.py', '.md', '.toml', '.typed'} or name == '.gitignore', name
    s = p.read_text(encoding='utf-8')
    assert not s or s.endswith('\n'), name
    assert all(line == line.rstrip() for line in s.splitlines()), name
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}', s), name
    if p.suffix == '.md':
        assert len(re.findall(r'^```', s, re.M)) % 2 == 0, name
        for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)', s):
            if '://' not in target:
                assert (p.parent / target.split('#')[0]).is_file(), (name, target)
                links += 1
for path in Path('tests').glob('test_*.py'):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.ClassDef) and re.match(r'[ABCD]\d{2}', node.name):
            counts[node.name[:3]] = sum(isinstance(n, ast.FunctionDef) and n.name.startswith('test_') for n in node.body)
assert sum(counts.values()) == 133 and {k:v for k,v in counts.items() if k.startswith('D')} == {'D01':13,'D02':13,'D03':2,'D04':1,'D05':3}, counts
for name in subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], text=True).splitlines():
    result = subprocess.run(['git', 'diff', '--no-index', '--check', '/dev/null', name], capture_output=True, text=True)
    assert result.returncode in (0,1) and not result.stdout and not result.stderr, (name, result.stdout, result.stderr)
subprocess.run(['git', 'diff', '--check'], check=True)
for pattern in ('.p1a-test-*', '.p1b-test-*', '.p1b-measure-*', '.p1c-measure-*', '.p1d-test-*', '.p1d-measure-*'):
    assert not list(Path('.').glob(pattern)), pattern
print(f'PASS: {len(files)} text files; {links} local links; 133 test methods; whitespace/fences/narrow secret scan; no leftover fixture directories')
print(dict(sorted(counts.items())))
PY
```
