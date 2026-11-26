# Implementation roadmap

Current status (2026-11-26): **P3B offline repair verified; live acceptance BLOCKED**. [P3B](P3B_REAL_REPOSITORY_ACCEPTANCE.md) adds tracked-state checkpoint checks in the adapter without modifying the frozen runtime. Session A completed actual repository planning through MCP; fresh Session B was blocked by the authenticated Codex usage limit before tool calls. The parent engineer completed offline repair and 289 tests pass, including all 267 prior tests unchanged. This does not satisfy the two-session real-development gate. [P3A](P3A_WORKING_INTEGRATION.md) retains its scoped synthetic acceptance; [P2E-3](P2E_3_RESEARCH_DECISION.md) retains its research evidence limits. Stop after the P3B local commit; no push, automatic live retry or next phase. Historical gates below retain their original scope.

Phase 0 was conditionally accepted. Phase 0.5 authorized documentation finalization only. The user subsequently authorized P1A storage implementation on 2026-11-17; [P1A_REPORT.md](P1A_REPORT.md) records its evidence. The user subsequently authorized P1B on 2026-11-18; [P1B_REPORT.md](P1B_REPORT.md) records that pass. The user subsequently authorized P1C on 2026-11-18; [P1C_REPORT.md](P1C_REPORT.md) records that pass. The user subsequently authorized P1D; [P1D_REPORT.md](P1D_REPORT.md) records that pass. Phase 2A offline harness and small smoke checks were subsequently authorized on 2026-11-21. No P2B/full campaign or paid experiment is authorized. Passing a gate is observed evidence for a bounded scope, not permission to begin another pass. Each pass stops after its report; subsequent work requires separate approval.

## Historical Phase 0.5 — readiness review

Finalize resource defaults, minimum-versus-optional scope, P1A schema/transactions, four pass boundaries, traceability, and an exact deterministic acceptance fixture. Check local document links and consistency. Local capability probes are permitted without installing packages or creating engine code; they are not runtime tests. Preserve the original Phase 0 inspection as historical evidence.

At the Phase 0.5 gate, the recommendation was **READY for P1A implementation upon separate approval**, based on a specified contract, mapped acceptance tests, and a successful local Python/FTS5 capability probe. That recommendation was not a P1A pass. Subsequent observed P1A test results are in the linked report; general durability remains unverified. Python 3.12+ is a target; only Python 3.14.5 / SQLite 3.53.4 was probed here. Research thresholds, full support matrix and release license do not block an isolated local P1A implementation.

## Phase 1 — four independently testable passes

All passes are offline, standard-library-first, and model-independent. [Requirements](REQUIREMENTS.md) define defaults and test IDs; [architecture](ARCHITECTURE.md) defines contracts. No automatic extraction, compression, embeddings, automatic truth/conflict resolution, research ledger, CLI/UI, serving stack, or model adapter belongs to the minimum implementation. Add ignore rules for generated database/WAL/test state when implementation begins. Do not change licenses or install dependencies speculatively.

### P1A — storage, schema, transactions, ingestion and idempotency

Implement schema version 1 only: project/episode creation, immutable accepted events, input limits, ownership, sequence allocation, replay semantics and structured errors. Verify Python and linked SQLite/FTS5 capabilities and required connection settings. Do not implement typed records, production FTS indexes, assembly or checkpoints in this pass; a disposable FTS capability probe is permitted.

Acceptance criteria are observed passes of A01–A08:

- Fresh initialization and reopen preserve the exact schema and data; foreign/unknown/malformed schemas are rejected without mutation; interrupted initialization has no partial schema.
- Ownership and composite FKs reject missing/cross-project references. IDs/types/timestamps/metadata and payload/batch limits obey the contract, including UTF-8 boundaries and atomic rejection of a bad batch.
- Identical replay returns original IDs/sequences; conflicting replay fails; mixed replay/new batches allocate consecutive new sequences; stale sequence expectations and competing writers cannot lose updates.
- Transaction, lock, disk/I/O, and recognizable corruption failures produce the specified errors without reporting partial success. Required pragmas are read back and verified; error injection is labeled as simulated where applicable.
- A01–A08 run offline with no model/service dependency, no payload logging, and no generated private/database artifacts committed. Report exact versions, commands, test counts, failures/skips, and unresolved limitations.

P1A is incomplete if any required acceptance test fails, is missing, or is skipped without an explicitly approved scope change. Documentation describing intended behavior is not evidence that these criteria passed. Stop after the P1A report.

### P1B — typed records, source references and scoped FTS5

Implement explicit records, source ownership, insert-only supersession, repository eligibility and literal-term retrieval. RecordStore uses schema version 2; upgrading version 1 requires an explicit, tested call and never happens on ordinary open. The latest authorization adds caller-declared categories/polarity/state and source spans. Preserve exact negation/numbers without model interpretation. Acceptance: B01–B06 pass and A01–A08 remain passing. Validate atomic record/source/index writes, deterministic ranking, filtering before limits, exact query/result boundaries and cross-project isolation. Stop after reporting evidence; do not implement assembly.

### P1C — deterministic byte-bounded context assembly

Implemented serialization format 1, mandatory-ID handling, optional packing, exact byte counts and explicit mandatory overflow; observed evidence is in [P1C_REPORT.md](P1C_REPORT.md). No schema change. Acceptance: C01–C04 and all earlier tests pass, including repeat-byte equality, default/overridden budgets, UTF-8 and metadata overhead, and no usable output on overflow. Stop after reporting evidence; do not implement checkpoints.

### P1D — checkpoints, restart recovery and crash boundaries

Implemented schema version 3 with tested migration, checkpoint retry identity/generations, bounded continuation state and explicit stale/missing outcomes; see [P1D_REPORT.md](P1D_REPORT.md) for observed evidence. Acceptance: D01–D05 and all earlier tests pass; synchronized process termination covers before/during/after commit; the [deterministic acceptance scenario](BENCHMARK_PROTOCOL.md) asserts exact source text after restart, numeric supersession, isolation and overflow. Process-kill tests do not certify power-loss durability. Stop after reporting evidence.

## Mandatory completion report for every pass

Report (1) changed files and observable behavior, (2) exact commands with working directory and relevant environment, (3) test IDs/counts and pass/fail/skip results, (4) observed versions and resource settings, (5) unresolved defects/assumptions, and (6) PASS or NOT PASSED for that pass. Distinguish real subprocess/SQLite observations from injected errors. Report incomplete checks honestly. Stop even when all tests pass; no automatic progression to the next pass or phase. Implementation narrative, test plans and a clean diff alone are not a completion gate.

## Phase 2 — lifecycle and deterministic benchmark harness

Optional later functionality: add explicit tombstoning/export/deletion semantics, derived-index rebuild and retention budgets. Any schema change requires tested migration from the prior version. Build synthetic workload families, isolated trusted oracles, scripted agents, baseline policies, trial manifests, and resource accounting. Keep all trials local and zero-API.

Independent gates: deletion excludes records and handles checkpoint references; corrupt-index rebuild preserves canonical evidence; known-good and known-bad solutions validate each oracle; cross-project/injection/negation fixtures behave as specified; identical seeds/configs reproduce scripted outcomes; budget stops and zero-success accounting are correct. Verify offline/no-network behavior with an appropriate process-level restriction where supported, not merely by mocking one client.

Scripted experiments test harness mechanics, not LLM capability. Register numeric success/cost criteria and sample-size planning before moving to confirmatory research.

## Phase 3 — optional bounded agent evaluation

With explicit approval, add model-agnostic agent/tokenizer interfaces and fake-adapter contract tests. Real evaluations may use an available local model without requiring a GPU; any API-credit use needs a separate approved provider/exposure/cost plan. The core stays usable without either. Do not install or run a serving stack merely because it appears in prior art.

Independent gates: serialization/token accounting validated for the actual adapter; worst-case cost reservation and retries tested with fakes; usage uncertainty prevents exact cost claims; task manifests and oracles frozen; paired trials against strong baselines complete within approved limits; failures and statistical uncertainty reported. A null or adverse result is a valid research outcome, not a reason to hide trials.

## Phase 4 — compression, retention, and cache studies

Only after reliable accounting and task-success evaluation, explore optional extraction/compression, task-distribution shifts, retention policies, and cache-sensitive ordering. Verify primary prior-art sources before positioning results. Keep raw evidence and transformation lineage; compare against strong compaction and lexical baselines under equal constraints.

Independent gates: fidelity tests cover negation, exceptions, exact values, unsupported assertions and temporal changes; amortization includes all processing/reconstruction costs; cache status is observed or explicitly unknown; held-out comparisons satisfy preregistered decision rules before any improvement claim. Successful experimentation may demonstrate no advantage.

## Release gate (future separate approval)

Choose an open-source license, audit dependencies and data provenance, document supported environments and deletion limitations, reproduce results from public synthetic artifacts, and review security/budget defaults. Publishing, deployment, or any UI is not authorized by this roadmap.

## Historical Phase 0.5 verification commands

Working directory: `/Users/swapy/Developer/episodic-memory`. These are historical documentation/capability checks, not current engine tests. Their ten-file/no-implementation assertions describe the Phase 0.5 snapshot; use the P1A report for current checks. No packages or external sources are required. Initial inspection used `git status --short`, `cat` on the existing documents and `rg -n` for stale phase/scope wording. The unrelated untracked `.DS_Store` is preserved.

Local capability probe (observed Python 3.14.5, SQLite 3.53.4, one matching row):

```sh
python3 - <<'PY'
import sys, sqlite3
print('Python:', sys.version)
print('SQLite:', sqlite3.sqlite_version)
conn = sqlite3.connect(':memory:')
conn.execute('CREATE VIRTUAL TABLE probe USING fts5(text)')
conn.execute('INSERT INTO probe(text) VALUES (?)', ('must not exceed 17 retries',))
print('FTS5 match:', conn.execute('SELECT text FROM probe WHERE probe MATCH ?', ('"retries"',)).fetchall())
conn.close()
PY
```

Structural and traceability check (expected 10 documents and 23 uniquely owned future test specifications):

```sh
python3 - <<'PY'
from pathlib import Path
import re
files = [Path('README.md'), Path('AGENTS.md'), *sorted(Path('docs').glob('*.md'))]
assert len(files) == 10
links = 0
for p in files:
    s = p.read_text(encoding='utf-8')
    assert s.startswith('# ') and s.endswith('\n'), p
    assert all(line == line.rstrip() for line in s.splitlines()), p
    assert len(re.findall(r'^```', s, re.M)) % 2 == 0, p
    for link in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)', s):
        assert '://' not in link, (p, link)
        assert (p.parent / link.split('#')[0]).is_file(), (p, link)
        links += 1
req = Path('docs/REQUIREMENTS.md').read_text()
rows = re.findall(r'^\| ([ABCD]\d{2}) \| (.*?) \| (P1[ABCD]) \|', req, re.M)
expected = {f'{letter}{n:02}' for letter, count in [('A',8),('B',6),('C',4),('D',5)] for n in range(1,count+1)}
assert len(rows) == 23 and {r[0] for r in rows} == expected
assert all(owner == 'P1' + test[0] for test, _, owner in rows)
covered = set(re.findall(r'\b[FN]\d{2}\b', ' '.join(r[1] for r in rows)))
assert {f'N{n:02}' for n in range(1,11)} <= covered
assert {'F01','F02','F03','F04','F05','F06','F08'} <= covered
for value in ['3.12+', '65536', '100', '1024', '50', '32768', '3000']:
    assert value in req, value
roadmap = Path('docs/IMPLEMENTATION_ROADMAP.md').read_text()
for phase in ['P1A', 'P1B', 'P1C', 'P1D']:
    assert f'### {phase}' in roadmap
assert 'READY for P1A' in roadmap
assert 'UNVERIFIED' in Path('docs/PRIOR_ART.md').read_text()
assert not list(Path('.').glob('*.py')) and not list(Path('docs').glob('*.py'))
print(f'PASS: {len(files)} documents; {links} local links; formatting/fences; 23 owned test specifications; all Phase 1 requirement IDs covered; defaults/pass gates; no root/docs Python implementation files.')
PY
```

Final repository checks:

```sh
git diff --check
git status --short
```

All project documents are currently untracked, so `git diff --check` alone cannot validate their whitespace; the Python check reads every document directly. A passing traceability check validates the specification's structure, not the behavior of future tests. No runtime implementation tests existed at that historical gate. Disk/WAL, migrations, concurrency, failure injection and crash recovery were not executed in Phase 0.5.

## Phase 2A — frozen offline harness

The latest authorization limits this pass to synthetic manifest generation/validation, B0–B3 baseline adapters, exact independent evidence scoring, bounded train/dev smoke execution and export. It does not implement the broader Phase 2 retention/deletion or scripted-agent work. Gates E01–E04 cover oracle/split integrity, policy contracts, scorer mutations and artifacts/offline regressions. Evidence and readiness are in [P2A_REPORT.md](P2A_REPORT.md). The [protocol lock](../benchmarks/protocol.json) binds code/specification/dataset hashes. Stop before P2B; do not evaluate held-out outcomes without separate approval.

## Phase 2B — controlled offline evaluation

Separately authorized: run the existing frozen 32 cases with unchanged B0–B3 policies and scoring using the [campaign plan](P2B_CAMPAIGN.md). F01 tests cover the explicit extension, original guards, frozen file preservation, complete coverage, independent rescoring, artifact integrity, paired/common-applicability analysis and timing validation. Gate evidence also requires two independent complete runs, identical deterministic outcomes and verified completion manifests. Stop before improved-policy development, expanded datasets or model experiments.

Observed P2B gate: 172 tests passed, two independently reproduced 128-row campaigns, verified rescoring and completion hashes. See [P2B_REPORT.md](P2B_REPORT.md) for exact commands, denominators and limitations. This completion does not authorize the next phase.
