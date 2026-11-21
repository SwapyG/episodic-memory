# P1B structured records and retrieval report

Date: 2026-11-18 (Australia/Perth). **P1B local gate: PASS. READY for P1C only upon separate authorization.** No P1C/D implementation, release, deployment, model call, package installation or external service access occurred. Changes are local and uncommitted; this task did not push them to GitHub.

## 1. Files added and modified

Added production modules: `src/episodic_memory/record_types.py`, `records.py`, `_record_database.py`.

Added verification: `tests/record_support.py`, `test_records.py`, `test_retrieval.py`, `test_record_storage.py`, `test_record_offline.py`, `measure_retrieval.py`.

Added this report. Modified `AGENTS.md`, `README.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/IMPLEMENTATION_ROADMAP.md`, `docs/THREAT_AND_FAILURE_MODEL.md`, `pyproject.toml`, `src/episodic_memory/__init__.py`, `_database.py`, `store.py`.

All five original P1A test/helper/runner files are byte-for-byte unchanged from commit `2237883`; a P1B test checks this against Git. P1A_REPORT.md, prior-art material and unrelated local files are unchanged. Runtime dependencies remain standard-library-only; package version is now 0.2.0. No license was selected and no release claim is made.

## 2. Architecture and database changes

`Store` still creates/accepts only canonical version-1 databases. New `RecordStore` creates/accepts version 2 and inherits the same event methods. The base implementation changes only factor out connection configuration, provide a private schema-initialization hook, and annotate context-manager return with Self so subclass methods remain visible to type-aware callers.

Schema 2 retains all version-1 source tables unchanged. It adds records, source references, one-to-one supersession links, external-content FTS5 plus its shadow tables, and insert/text-update/delete index-maintenance triggers. Composite FKs bind references to a single project. Record IDs are public stable identifiers; SQLite rowid is only an internal FTS join key. Full DDL and contracts are linked from [architecture](ARCHITECTURE.md).

New records are active or provisional, carry explicit polarity, and preserve exact text. Explicit replacement retires an older record to superseded state. A newly inserted active record may replace one preexisting active/provisional record; same-batch targets, reused IDs, repeated targets and cycles cannot be created through the API. Contradictory unsuperseded records coexist; no text-derived truth or conflict resolution is attempted.

Source references identify exact events and optionally one nonempty Unicode code-point span per event. Whole-event references use two null endpoints. Both endpoints are validated against the accepted source payload; no byte/grapheme conversion or source-text normalization occurs. Referencing a source does not prove that it supports the record's assertion.

Opening a version-1 file through RecordStore fails before schema/journal mutation. Explicit `upgrade_to_records` verifies version 1, acquires the write transaction, checks again, creates version-2 additions and updates user_version atomically. It neither rewrites source rows nor automatically upgrades on open. Callers must close all application clients. The tested SQLite-backup-copy procedure upgrades a copy while leaving the original version-1 file unchanged. There is no downgrade.

## 3. Public interfaces and resource contracts

| Interface | Behavior |
| --- | --- |
| `RecordStore(path, config=None, api_version=1)` | New/verified schema-2 storage; thread-confined, offline, explicit close/context manager. |
| `RecordConfig` | Inherits event/batch/busy limits; adds query bytes (default/max 1024) and result cap (default/max 50), each configurable downward. |
| `RecordInput`, `SourceRef` | Caller-supplied text/category/polarity/state/revision and explicit lineage/span metadata. |
| `Record`, `RetrievalMatch` | Immutable stored values; retrieval result includes exact record, BM25 score and stale flag. |
| `put_records(project_id, records)` | Atomic insertion of 1..100 records, source rows, index changes and replacements; no record-style idempotent upsert. |
| `get_record(project_id, record_id)` | Exact historical readback including provisional/superseded state and replacement links; not a current-fact assertion. |
| `retrieve(project_id, query, ...)` | Literal lexical terms, project/state/revision eligibility before result limiting, stable ranking. |
| `check_integrity()` | Structural/FK/lineage/state/index checks; no repair or semantic validation. |
| `upgrade_to_records(path, config=None)` | Explicit one-way upgrade of an existing canonical version-1 file. |

Record text has a fixed 65536-byte maximum, each record has 1..100 unique source events, and record batch size follows max_batch_events (initially 100). Query flags must be booleans; limits must be integers excluding booleans. Caller records may use the original constraint/fact/decision/note categories and the newly requested requirement/observation/hypothesis categories. Polarity is affirmed/negated/unknown; unknown is the default. Temporal validity consists of source-event ordering/times, explicit supersession and caller fingerprints; validity intervals remain deferred by the existing contract.

## 4. Tests and requirements-to-tests matrix

All results below are observed, not planned. Temporary databases and synthetic fixtures live inside the repository and are removed by the test harness. Boundary subtests are additional checks within the method counts.

| Requirement | Executed class and file | Passed methods | Covered behavior |
| --- | --- | --- | --- |
| B01 / F02, N07 | `B01Records`, [test_records.py](../tests/test_records.py) | 7 | Exact text/category/polarity round trips, numeric/negated wording, whole-source/code-point spans, missing/foreign sources, ownership FKs, source hash checks, text/batch/source boundaries, duplicate IDs, sorted lineage. |
| B02 / F03, F08, N05 | `B02Retrieval`, [test_retrieval.py](../tests/test_retrieval.py) | 8 | FTS matching, BM25 versus ID ordering, BINARY ties/reopen stability, special/operator/injection-like input, empty queries, 1023/1024/1025-byte queries, 512 literal terms, caps 0/1/49/50/51, lower settings, cross-episode matching, project/state/revision filtering before LIMIT. |
| B03 / F03, N03, N08 | `B03Storage`, [test_record_storage.py](../tests/test_record_storage.py) | 12 | New v2/reopen; rejected implicit upgrade/unsupported versions/schema changes; explicit and backup-copy upgrades preserve events; injected migration failures roll back tables/index/version; atomic record/source/relation/state/commit failures; defensive FTS trigger behavior; corrupted index/orphan state detection; competing replacements. |
| B04 / F06 | `B04Supersession`, [test_records.py](../tests/test_records.py) | 4 | Exact old/new negation and numeric values, current retrieval excludes old history, conflicting records coexist, invalid/cross-project/duplicate/cyclic links rejected, chains and explicit provisional replacement. |
| B05 / F06, N07 | `B05Eligibility`, [test_retrieval.py](../tests/test_retrieval.py) | 2 | Durable versus current/mismatched/missing fingerprints; stale evidence opt-in and labelled; provisional evidence opt-in and labelled. |
| B06 / N02, N04, N06, N07, N09, N10 | `B06Offline`, [test_record_offline.py](../tests/test_record_offline.py) | 3 | Fresh-process socket-denied upgrade/records/FTS; no payload disclosure in output/diagnostics; original tests unchanged; no P1C/D API. |

Final suite: **75 tests passed, 0 failures, 0 errors, 0 skips; network audit attempts: 0** (`Ran 75 tests in 0.590s`). This comprises 39 original P1A methods plus 36 P1B methods. Intermediate suites of 59, 71 and 74 tests also passed as coverage was added. No assertions were disabled or weakened.

Exact implementation verification commands, from `/Users/swapy/Developer/episodic-memory`:

```sh
PYTHONPATH=src python3 tests/run_offline.py
python3 -m compileall -q src tests
PYTHONPATH=src python3 -c "import episodic_memory as m; from episodic_memory._database import capabilities; print('package', m.__version__); print('Python/SQLite', capabilities()); print('record config', m.RecordConfig()); print('P1B imports OK')"
PYTHONPATH=src python3 tests/measure_retrieval.py
git diff --check
git status --short
```

Observed outputs: suite summary above; compilation exit 0 with no output; import probe prints package 0.2.0, Python/SQLite ('3.14.5', '3.53.4'), RecordConfig(max_event_bytes=65536, max_batch_events=100, busy_timeout_ms=3000, max_query_bytes=1024, max_results=50), and `P1B imports OK`. Git diff check exits 0 without diagnostics. Git status lists only the intended modified/new files named above. Measurements are reproduced below; no API/model calls or installation are needed.

## 5. P1A regression results

Before any implementation changes, the existing suite was executed unchanged: **39 passed in 0.338s, zero socket-audit attempts**. It passed again after factoring connection/schema initialization. The final 75-test run includes every original test, covering event idempotency, ownership, byte limits, independent-process writer conflicts, event process kills and fault handling. The original class groups retain counts A01=3, A02=7, A03=4, A04=6, A05=3, A06=5, A07=7, A08=4.

Additional version-2 tests verify unchanged source rows, event hashes, original replay IDs and sequence behavior after upgrade. The original P1A tests run against Store/version 1; this is not a claim that every P1A fault test was separately parameterized over RecordStore/version 2.

## 6. FTS correctness and isolation findings

Queries are byte-validated first, split into Unicode alphanumeric runs, quoted, joined with AND and passed as one bound MATCH value. SQL identifiers are fixed. Operator-looking input such as OR, quotes, colons, asterisks and SQL snippets is treated as text/term separators, never executable SQL or advanced FTS syntax. Empty/punctuation-only queries return no matches without fallback.

Tests distinguish BM25 ranking from ID sorting and independently check exact tie order. Adversarial fixtures put 100 foreign records, 60 stale records and provisional/superseded records ahead of a less-relevant eligible record; limit=1 still returns the eligible same-project record. Retrieval always excludes superseded records. Optional stale/provisional results retain explicit flags/state. Exact historical get_record is separate from current retrieval.

FTS counts in the experiment use MATCH against a term present in every indexed record; an external-content table's unqualified COUNT alone would not prove that its inverted index was populated. Opening/check_integrity compare the inverted index against canonical content. Rollback tests verify both search results and canonical/source/relation counts after failures.

Global FTS corpus statistics still affect scores across projects and retained historical records. Content isolation is tested; statistical/timing isolation for hostile tenants is not promised. Ranking is deterministic only for fixed contents/settings/SQLite build. Lexical retrieval does not establish completeness, entailment or task success.

## 7. Controlled local performance observations

Environment: Python 3.14.5, SQLite 3.53.4, Darwin 27.0.0 arm64. Three independent temporary databases per size/condition; fixed synthetic short text, one same-project source reference per record; batches of 100. Indexed/control order is counterbalanced. Initialization and record-object construction are excluded from ingestion timing; validation, canonical writes, returned-record hydration, trigger indexing and commits are included. There was no optimization after measurement.

The control uses a disposable schema-2 database with only the insertion indexing trigger deliberately removed, so canonical rows have no FTS entries. This is an experimental cost control, not a supported search mode or a production fallback. Real indexed-record counts were exactly 100, 1000 and 5000; control MATCH counts were zero.

| Records | Indexed ingestion trials (ms) | Control ingestion trials (ms) | Median difference (ms) | Indexed DB growth (bytes) | Control DB growth (bytes) |
| --- | --- | --- | --- | --- | --- |
| 100 | 3.103 / 2.999 / 2.907 | 6.928 / 2.485 / 2.235 | 0.514 | 40960 | 28672 |
| 1000 | 30.590 / 30.118 / 30.073 | 21.945 / 21.662 / 21.835 | 8.283 | 319488 | 258048 |
| 5000 | 153.118 / 153.512 / 153.992 | 108.794 / 108.030 / 110.031 | 44.718 | 1462272 | 1273856 |

Growth is main-database size after WAL checkpoint minus its pre-ingestion size; values were identical across three trials at each size. Indexed-minus-control growth was 12288 / 61440 / 188416 bytes. These differences approximate incremental indexing effects in this fixture, not exact universal per-record costs. Pre-checkpoint indexed WAL snapshots were 74192 / 1104192 / 4190072 bytes, not measured peak usage. The first 100-record control trial was slower than indexed trials; all observations are retained, with no claim of statistical significance.

Warm retrieval has 20 measured repetitions per query/limit/trial after one excluded warm-up, for 60 samples per cell. Values include API validation, SQL, ranking and result/source metadata hydration. p95 uses the nearest-rank sample. A broad `telemetry` query matches all records; selective `module42` matches 1, 10 or 50 records respectively.

| Records | Broad limit 1 median / p95 (ms) | Broad limit 50 median / p95 (ms) | Selective limit 1 median / p95 (ms) | Selective limit 50 median / p95 (ms) |
| --- | --- | --- | --- | --- |
| 100 | 0.061 / 0.066 | 0.317 / 0.345 | 0.031 / 0.034 | 0.030 / 0.032 |
| 1000 | 0.350 / 0.365 | 0.619 / 0.645 | 0.041 / 0.043 | 0.089 / 0.090 |
| 5000 | 1.590 / 1.665 | 1.850 / 1.936 | 0.058 / 0.061 | 0.328 / 0.361 |

Every measured retrieval asserts result count equals min(limit, eligible matches). These are warmed local observations on a small, regular corpus, not production-scale or cold-cache results. Sample repetitions are dependent, no confidence intervals or speedup claims are made, background load is not controlled, and a result cap does not bound total matching/ranking work. Costs for models, inference, compression or real agent tasks were not measured because those components are absent.

## 8. Security and data-integrity review

Reviewed all tracked production changes and complete new source/test/measurement files. SQL values remain parameterized; only fixed identifiers and validated integer PRAGMAs are interpolated. Query parsing cannot inject FTS operators. Source/project relations and supersession links use composite ownership constraints plus validation inside one write transaction. Provisional/unknown-polarity labels are never promoted by inference. Memory content is never executed or converted into tool permissions.

Index maintenance shares canonical transactions. Tests inject failures after record/source/index work, around relation/state changes and at COMMIT; rollback preserves old current state and removes partial new rows/index entries. Missing lineage, inconsistent superseded state, altered schema/trigger and empty/corrupt index are detected in the tested cases. No automatic repair is offered. Read operations use a consistent snapshot for record, source and relation metadata.

Two independent thread-confined connections racing to replace one record yield exactly one commit and one explicit rejection. Schema migration depends on caller-arranged exclusive application ownership; SQL write locks cannot prove idle external clients are closed. Error text remains fixed/payload-free and no library logs are emitted. Socket audit hooks and runtime import inspection show no network/model dependency in exercised paths; audit hooks are not an OS-wide sandbox.

Original ignore rules exclude temporary databases/WAL/SHM, credentials and caches. No secrets or private corpus were introduced. A narrow static secret-pattern scan is supplementary evidence, not a guarantee that all possible secret formats can be detected.

## 9. Known limitations

Only the observed local platform/build is tested. Exact FTS shadow-schema matching may reject other SQLite implementations/builds; portability is not certified. No wheel build, installation or standalone static type checker was run; no build/test dependency was installed. P1A's power-loss, filesystem, hard-deadline and lifetime-database-quota limitations remain.

FTS integrity and structural checks run on open or explicit check_integrity, not before every query. Direct external tampering while a store is open can cause missing/incorrect candidates until checked. Source spans are validated against source length at insertion; integrity checks do not re-prove all span bounds against subsequently externally modified events. Hashes and lineage do not authenticate facts. The application API does not expose text mutation or deletion, though direct SQLite access by the owner remains possible.

The record API is insert-only, not idempotent: after an uncertain response, inspect the known record IDs and their sources before deciding whether to retry. Source-event ingestion retains its original idempotency. Validity intervals, automatic contradiction links, embeddings, extraction and scoring confidence are absent. Supersession is explicit one-to-one; records cannot be reactivated or promoted in place. A new active replacement can explicitly supersede a provisional record.

Local timings are not evidence of minimum task-success rates, inference savings or general cost optimality. Prior art remains unverified; no citations or novelty claims were added.

## 10. Specification clarifications

The latest user authorization takes precedence over the smaller Phase 0.5 record model. Accordingly P1B adds requirement/observation/hypothesis categories while retaining constraint/fact/decision/note; explicit polarity/state; and optional source spans. These are caller metadata, not a governance or reasoning subsystem.

Temporal validity remains the documented fingerprint/source-order/supersession model. No interval contract was specified for P1B, and the existing requirements explicitly defer intervals. Contradictory records remain independent; no additional graph is needed by the approved contract.

Separate RecordStore and explicit upgrade_to_records preserve unchanged version-1 Store behavior and satisfy the prohibition on silent migration. Provisional/stale opt-in retrieval, historical get_record and explicit integrity checking make eligibility and diagnostics reviewable without implementing context assembly. No unapproved scope deviation remains pending.

## 11. Readiness decision

**READY for P1C implementation after separate approval**, based on the local B01–B06 gate and unchanged A01–A08 regressions. This is readiness to build against the specified API, not a production-readiness or scientific-success claim. P1C context assembly and P1D checkpoint/resume remain absent. Stop after this report.

## Supplementary structural verification command

This checks documents, new-file diffs, test declaration counts and narrow secret patterns. It does not replace executing the tests.

Observed result: `PASS: 34 text files; 54 local links; 75 test-method declarations mapped to A01-B06; formatting/diff/narrow secret scan; no named temporary directories`.

```sh
python3 - <<'PY'
import ast
from pathlib import Path
import re
import subprocess
files = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], text=True).splitlines()
links = 0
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
for name in subprocess.check_output(['git', 'ls-files', '--others', '--exclude-standard'], text=True).splitlines():
    result = subprocess.run(['git', 'diff', '--no-index', '--check', '/dev/null', name], capture_output=True, text=True)
    assert result.returncode in (0,1) and not result.stdout and not result.stderr, (name, result.stdout, result.stderr)
subprocess.run(['git', 'diff', '--check'], check=True)
counts = {}
for path in Path('tests').glob('test_*.py'):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node, ast.ClassDef) and re.match(r'[AB]\d{2}', node.name):
            counts[node.name[:3]] = sum(isinstance(n, ast.FunctionDef) and n.name.startswith('test_') for n in node.body)
assert counts == dict(zip(['A01','A02','A03','A04','A05','A06','A07','A08','B01','B02','B03','B04','B05','B06'], [3,7,4,6,3,5,7,4,7,8,12,4,2,3])), counts
for pattern in ('.p1a-test-*', '.p1b-test-*', '.p1b-measure-*'):
    assert not list(Path('.').glob(pattern)), pattern
print(f'PASS: {len(files)} text files; {links} local links; 75 test-method declarations mapped to A01-B06; formatting/diff/narrow secret scan; no named temporary directories')
PY
```
