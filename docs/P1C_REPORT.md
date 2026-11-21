# P1C — deterministic context assembly report

Date: 2026-11-18. Scope: P1C only. **Gate PASSED locally; READY for P1D after separate authorization.** No checkpoint/resume implementation was added. This is implementation-readiness evidence, not agent-success or production-readiness evidence.

## Starting state and changed files

Started on `master`, tracking `origin/master`, with the previously completed P1B changes still uncommitted. The P1A commit is `2237883`. P1B files and earlier tests were preserved; no commit, push or remote operation was performed in this pass. Consequently a diff against HEAD includes both P1B and P1C work.

Added in P1C:

- [context.py](../src/episodic_memory/context.py): assembler and immutable output types.
- [test_context.py](../tests/test_context.py): 26 acceptance tests grouped C01–C04.
- [measure_context.py](../tests/measure_context.py): bounded synthetic local measurements.
- [P1C_REPORT.md](P1C_REPORT.md): this evidence report.

Changed in P1C:

- [records.py](../src/episodic_memory/records.py): factor literal parsing and snapshot-owned retrieval into private shared helpers; preserve public retrieval behavior.
- [errors.py](../src/episodic_memory/errors.py): typed eligibility and mandatory-overflow failures.
- [__init__.py](../src/episodic_memory/__init__.py), [pyproject.toml](../pyproject.toml): public exports and package version 0.3.0.
- [AGENTS.md](../AGENTS.md), [README.md](../README.md), [ARCHITECTURE.md](ARCHITECTURE.md), [REQUIREMENTS.md](REQUIREMENTS.md), [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md), [THREAT_AND_FAILURE_MODEL.md](THREAT_AND_FAILURE_MODEL.md): authorization, final contracts, usage, traceability and limitations.

The existing P1A/P1B test files, schema definitions, migration code, source-event storage and earlier reports were not edited by P1C. Changes to `_database.py` and `store.py` visible against HEAD predate this pass and belong to P1B.

## Public API and decisions

```python
ContextAssembler(store).assemble_context(
    project_id, query, *, current_fingerprint=None,
    mandatory_ids=(), byte_budget=32768, policy="current-v1",
)
```

The assembler composes an open RecordStore. It owns no connection lifetime and exposes no checkpoint or resume API. Store and assembler remain thread-confined. Schema stays at version 2; there is no migration.

Only `current-v1` is accepted. It uses P1B's literal lexical query, BM25 ascending and BINARY ID tie order. Active records qualify when durable (null fingerprint) or equal to the caller's current fingerprint. Provisional, superseded and mismatched/missing-current revision evidence is excluded. Pinning such a record raises `IneligibleRecord(record_id, reason)`; it is never silently replaced or promoted. Unknown polarity remains explicit. P1B's separate opt-in historical evidence API is unchanged.

Mandatory input is a list/tuple, at most 100 references and 50 distinct IDs. IDs are validated, deduplicated and BINARY sorted, then included first. Missing pins raise InvalidInput; foreign pins raise ProjectMismatch. A known conflict that requires multiple records is represented by pinning every required side. All are included or the call fails; no winner is inferred. Unpinned competing statements are independent optional candidates, with ordinary omissions disclosed.

The result cap is inherited from RecordConfig (default/maximum 50, configurable downward). Retrieval applies the cap before removing pinned duplicates and does not backfill. Thus there are at most 100 unique selected/considered records, and often fewer. Matching/ranking work inside FTS is still corpus-dependent.

Mandatory reads, optional retrieval and source/relationship hydration share one SQLite read snapshot. After complete hydration, the read transaction ends and immutable record values are serialized. The concurrency test commits a replacement through a separate writer thread between mandatory loading and retrieval: the in-progress bundle retains the consistent earlier state, and the next call sees the replacement.

`ContextBundle` is a frozen dataclass with `payload: bytes`, `record_ids: tuple[str, ...]`, `omissions: tuple[Omission, ...]`, `retrieved_count`, and `candidate_limit`. `Omission` is frozen too. `serialized_bytes` equals `len(payload)` exactly. Counts outside the payload are diagnostics, not model context or token estimates.

`RequiredContextOverflow` inherits BudgetExceeded and exposes `required_bytes`, `provided_bytes`, `mandatory_ids`, `omitted_count`. It contains no partial bundle/payload. Its size is the mandatory-plus-omissions envelope, not an optimization claim about the smallest conceivable representation. Error messages contain no record/query text. Eligibility reasons are `provisional`, `superseded`, or `stale`.

## Serialization and packing specification

Format 1: strict UTF-8 JSON, `ensure_ascii=False`, `sort_keys=True`, `separators=(',', ':')`, no newline. Entire payload bytes, including wrappers, escaping and metadata, count against budget.

| Object | Fields / order |
| --- | --- |
| Top level | `format_version=1`, `data_role="untrusted_memory"`, `policy="current-v1"`, `project_id`, `current_fingerprint`, `records`, `omissions`. Keys sorted lexically. |
| Record | `record_id`, `kind`, exact `text`, `polarity`, `state`, `repository_fingerprint`, `stale`, `sources`, `supersedes`. Active state and false stale under this policy. |
| Source | `event_id`, `start`, `end`; whole event has null endpoints, otherwise P1B code-point offsets. Sources BINARY-sorted by event ID. |
| Omission | `record_id`, `reason="byte_budget"`; omissions BINARY-sorted by record ID. |
| Record array | Deduplicated mandatory IDs in BINARY order, followed by retained optional candidates in retrieval order. |

No timestamp, query text, BM25 score or nondeterministic identifier is generated by assembly. Existing source IDs are retained. JSON escaping preserves decoded wording, including negation, numbers, emoji, quotes, backslashes and control characters. Data is not assigned a system role or executed.

First serialize mandatory records with every optional candidate omitted. If that whole envelope exceeds budget, raise overflow, even if omission metadata is the cause. Otherwise consider each optional record once, tentatively appending the entire record and removing its omission. Keep it only if the whole new payload fits; continue past oversized records. Never truncate or summarize. Empty envelopes must fit too. An omission list describes only considered eligible candidates; it says nothing about candidates beyond the cap, lexical misses or missing history.

Default budget is 32768 bytes. The approved requirements specify a default, **not a numeric maximum**: explicit larger positive Python integers remain valid. Bool, noninteger and nonpositive values fail. There is no budget-sized allocation. Candidate/text/source limits bound assembly inputs; up to 51 complete serializations are performed. JSON control escapes may expand text sixfold; output budget is not a peak-memory limit or runtime deadline.

## Executed tests and traceability

Before implementation: **75 tests passed in 0.586s, zero network audit attempts**. Final suite: **101 tests passed in 0.725s; 0 failures, 0 errors, 0 skips; zero network audit attempts**. It includes all 39 P1A and 36 P1B methods unchanged, plus 26 P1C methods. Boundary subtests are not additional methods.

The first 98-test development run had one new test failure: its expected rank incorrectly put short documents ahead of a document with repeated query terms. The fixture expectation was corrected to the observed and existing BM25 contract; retrieval behavior was not changed. The subsequent 98-test run passed, followed by the final 101-test run after adding escape-expansion, maximum candidate-union and read-COMMIT failure tests. No earlier assertion was weakened.

All C test methods are in [test_context.py](../tests/test_context.py).

| Gate / requirements | Class | Passed methods | Evidence and negative cases |
| --- | --- | --- | --- |
| C01 / F04, F08, N05, N08 | C01Serialization | 7 | Independently constructed format expectation; exact Unicode/control text and source spans; actual byte count; exact B/B+1 fit and B-1 overflow; default 32768 and explicit 65536; invalid types/bools/zero/negative/unknown policy; immutable nested output; repeat/reopen byte equality; unknown polarity; 65536-byte control text expands and is counted. |
| C02 / F04, F06, N07 | C02Mandatory | 5 | Mandatory-first BINARY order and dedup; 50/51 distinct and 100/101 raw-reference boundaries; missing/foreign/malformed IDs/project; superseded/provisional/stale pins rejected with reasons; current fingerprint eligible; required contradictory negation/numeric pair either both included or overflow. |
| C03 / F03, F04, F06, F08, N05 | C03Packing | 8 | BM25 versus ID rank and tie order; oversized candidate skipped, later small record included; immutable honest omissions; optional exact-fit/B-1; omission-envelope overflow; empty/punctuation/literal queries and 1024/1025-byte limits; project filtering and configured caps before dedup without backfill; 50 pins plus 50 candidates; unpinned opposing text retained or visibly omitted without inferred resolution. |
| C04 / N02, N03, N04, N06, N07, N08, N09, N10 | C04Consistency | 6 | Concurrent writer snapshot consistency; injected read and read-COMMIT failures roll back with no bundle and permit reuse; unchanged schema/content; no payload logs; closed-store rejection; fresh-process exact context after intervening events, replacement, project collision and overflow; child process socket denial; no checkpoint/resume API. |
| A01–A08 | Original P1A classes | 39 | Capabilities, schema, ownership, limits, idempotency, transactions, process-kill boundaries, storage failures and offline/hygiene checks rerun. Original five test/helper files also compared byte-for-byte to commit 2237883 by B06. |
| B01–B06 | Existing P1B classes | 36 | Metadata/source fidelity, FTS literal parsing/ranking, migration/index atomicity, supersession, stale/provisional eligibility and offline checks rerun. |

P1A tests retain their version-1 store; this is not a claim that all earlier fault cases were separately parameterized over schema 2. The existing B06 method named `test_no_p1c_or_p1d_and_original_tests_unchanged` checks absence of those methods on RecordStore; it still passes because assembly is a separate component. It no longer implies that the entire package has no P1C implementation.

Exact verification commands executed from the repository root:

```sh
PYTHONPATH=src python3 tests/run_offline.py
python3 -m compileall -q src tests
PYTHONPATH=src python3 -c "import episodic_memory as m; from episodic_memory._database import capabilities; print('package',m.__version__); print('Python/SQLite/FTS5',capabilities()); print(m.RecordConfig())"
PYTHONPATH=src python3 tests/measure_context.py
git diff --check
git diff --stat
git status --short --branch
```

Compilation and diff whitespace check exited 0. The capability probe printed package 0.3.0, Python/SQLite `('3.14.5', '3.53.4')`, and RecordConfig values 65536 event bytes / 100 events / 3000 ms / 1024 query bytes / 50 results. FTS5 was actually exercised by the capability function, not inferred from version numbers. Source/test/doc inspection also used local `cat`, `sed`, `rg` and `git diff`; no remote verification was performed.

## Local resource measurements

Environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64, 10 logical CPUs reported by Python. CPU marketing model and physical RAM could not be read by the optional sysctl probes in this environment and remain unverified. No hardware-specific performance claim is made.

Four independent temporary fixtures: 100/1000/5000 short records and 1000 long records. Each record has one source, explicit negated polarity, a numeric constraint, and Unicode wording. Text is a short fixed prefix plus `é😀 detail ` repeated once or 100 times. IDs are fixed; the source event gets a stable generated ID per fixture. Two records are mandatory. Broad query matches every record; selective module42 matches 1% of records. P1B cap is 50. Budgets are 8192, 32768 and 131072 bytes.

One excluded warm-up per cell, then 30 timed API calls; 24 cells / 720 measured calls. Timing includes validation, snapshot reads, FTS ranking, hydration and full serialization/packing, but excludes database setup/ingestion. Every measured result asserts exact equality to that cell's warm-up, required-prefix IDs and byte-budget compliance. SQLite/OS caches are warmed by setup and earlier calls; no cold-cache claim. Median and nearest-rank p95 are reported; there are no confidence intervals, independent-trial claims or statistical speedup conclusions. Background load is uncontrolled. All cells are retained below; no optimization followed measurement.

| Records / text | Query | Budget | Output bytes | Included / omitted | Median / p95 ms |
| --- | --- | --- | --- | --- | --- |
| 100 / short | broad | 8192 | 8035 | 22 / 28 | 2.350 / 2.463 |
| 100 / short | broad | 32768 | 15092 | 50 / 0 | 2.721 / 2.760 |
| 100 / short | broad | 131072 | 15092 | 50 / 0 | 2.716 / 2.808 |
| 100 / short | selective | 8192 | 1047 | 3 / 0 | 0.063 / 0.069 |
| 100 / short | selective | 32768 | 1047 | 3 / 0 | 0.061 / 0.064 |
| 100 / short | selective | 131072 | 1047 | 3 / 0 | 0.062 / 0.069 |
| 1000 / short | broad | 8192 | 8035 | 22 / 28 | 2.647 / 2.787 |
| 1000 / short | broad | 32768 | 15092 | 50 / 0 | 3.114 / 3.339 |
| 1000 / short | broad | 131072 | 15092 | 50 / 0 | 3.045 / 3.168 |
| 1000 / short | selective | 8192 | 3738 | 12 / 0 | 0.278 / 0.288 |
| 1000 / short | selective | 32768 | 3738 | 12 / 0 | 0.264 / 0.293 |
| 1000 / short | selective | 131072 | 3738 | 12 / 0 | 0.267 / 0.279 |
| 5000 / short | broad | 8192 | 8035 | 22 / 28 | 3.910 / 3.955 |
| 5000 / short | broad | 32768 | 15092 | 50 / 0 | 4.321 / 4.586 |
| 5000 / short | broad | 131072 | 15092 | 50 / 0 | 4.283 / 4.388 |
| 5000 / short | selective | 8192 | 8137 | 22 / 30 | 2.414 / 2.465 |
| 5000 / short | selective | 32768 | 15698 | 52 / 0 | 2.958 / 3.586 |
| 5000 / short | selective | 131072 | 15698 | 52 / 0 | 3.162 / 3.686 |
| 1000 / long | broad | 8192 | 7412 | 3 / 47 | 2.985 / 3.360 |
| 1000 / long | broad | 32768 | 31975 | 18 / 32 | 4.997 / 5.364 |
| 1000 / long | broad | 131072 | 84392 | 50 / 0 | 6.783 / 7.219 |
| 1000 / long | selective | 8192 | 7265 | 4 / 8 | 0.397 / 0.406 |
| 1000 / long | selective | 32768 | 20370 | 12 / 0 | 0.504 / 0.528 |
| 1000 / long | selective | 131072 | 20370 | 12 / 0 | 0.511 / 0.516 |

Measurement script reported zero network attempts. Selective cells can include 52 records: 50 matches plus two nonmatching pins. Broad cells include their pins within the 50-result cap. These are engineering observations only: no inference cost, model token count, compression benefit or actual agent task success was measured. Peak memory and worst-case latency were not measured.

## Security review and limitations

Reviewed the changed production paths, new tests/measurement code, existing tracked diff and documentation for budget arithmetic, silent omission, project leaks, snapshot mixing, escaping and scope. Complete payload serialization determines every decision, so metadata/escaping overhead is counted. SQL values remain bound parameters; the private helper is called only after validation and within a read transaction. No database schema, dependency, network client, model adapter, UI or deployment was added.

JSON framing and `untrusted_memory` do not guarantee downstream prompt-injection resistance. Caller-provided fingerprints and source assertions are not authenticated truth. Required-conflict completeness depends on the caller identifying and pinning every side; optional selection is not conflict detection. Null fingerprints mean caller-declared durable, not verified universally current.

Snapshot consistency is not freshness after return. The tested writer interleaving is evidence for that boundary, not an exhaustive concurrency proof. External database tampering is outside the normal API; open/integrity checks do not revalidate every invariant for every read. Global BM25 corpus statistics can reflect foreign/historical records even though their text is excluded. Lexical misses and beyond-cap candidates remain unknown, not reported as exhaustive omissions.

No hard query deadline, lifetime database quota, peak-memory cap, power-loss guarantee or cross-platform certification is provided. Only the reported Python/SQLite/macOS environment was exercised; no package installation, wheel build or external static type checker was run. Prior art remains unverified. There were no paid/API/model calls or package installations.

## Specification clarifications and deviations

Format 1 was previously a design, not a persisted/exported implementation. It is finalized here with the P1B polarity/state/span metadata and the latest P1C omission-reason requirement: `sources` replaces the planned `source_event_ids`; `omissions` replaces `omitted_ids`. Explicit untrusted-data role, policy/current fingerprint and supersedes metadata are included. This requires no database migration or version-2 context format because no prior format-1 implementation existed.

The newly explicit 100-raw-reference ceiling bounds duplicate-input processing; the approved 50-distinct ceiling is unchanged. This is a documented extra input limit. Budget 32768 remains only a default, honoring the normative requirements rather than inventing a hard maximum. Runtime defaults can be supplied by callers per request; no separate assembly configuration object is added.

The current-context policy intentionally does not import P1B's stale/provisional opt-in flags. Such records remain available in the separate labelled retrieval API; they cannot be silently treated as current context. Explicit required conflicts use existing mandatory pins; no relation graph or inference engine was introduced. A separate ContextAssembler preserves component boundaries and the unchanged Store/RecordStore interfaces.

## Readiness and stop boundary

**READY for P1D after separate user approval**, based on the observed C01–C04 gate and P1A/P1B regressions. No unresolved P1C test failure remains. P1D must still implement and validate checkpoint schema/migration, generation/idempotency contracts, stale-checkpoint behavior, restart recovery and crash boundaries. Source-store reopen in this pass is not checkpoint recovery and does not satisfy D01–D05. Stop after P1C.

## Structural verification

Observed: `PASS: 38 text files; 77 local links; 101 test methods; whitespace/fences/narrow secret scan; no leftover fixture directories`. This is a supplementary formatting/link/static check, not proof that all possible secrets or defects are absent. The initial baseline rerun redirected diagnostics to `/tmp/episodic-baseline.log`; that temporary log was removed. No runtime implementation or database was created outside the repository.

Exact structural check:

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
        if isinstance(node, ast.ClassDef) and re.match(r'[ABC]\d{2}', node.name):
            counts[node.name[:3]] = sum(isinstance(n, ast.FunctionDef) and n.name.startswith('test_') for n in node.body)
assert sum(counts.values()) == 101 and {k:v for k,v in counts.items() if k.startswith('C')} == {'C01':7,'C02':5,'C03':8,'C04':6}, counts
for name in subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], text=True).splitlines():
    result = subprocess.run(['git', 'diff', '--no-index', '--check', '/dev/null', name], capture_output=True, text=True)
    assert result.returncode in (0,1) and not result.stdout and not result.stderr, (name, result.stdout, result.stderr)
subprocess.run(['git', 'diff', '--check'], check=True)
for pattern in ('.p1a-test-*', '.p1b-test-*', '.p1b-measure-*', '.p1c-measure-*'):
    assert not list(Path('.').glob(pattern)), pattern
print(f'PASS: {len(files)} text files; {links} local links; 101 test methods; whitespace/fences/narrow secret scan; no leftover fixture directories')
print(dict(sorted(counts.items())))
PY
```
