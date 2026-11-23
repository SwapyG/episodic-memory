# P2D-R research-readiness report

2026-11-23. **Decision B: repair or expand workload realism first. Existing corpus NOT READY for comparative research claims.** P2D-O remains useful for registered fixture/oracle engineering checks. This audit does not revoke those observed checks or promote them into coding-agent evidence.

## Findings

All six families were inspected. Settlement, intervals, archive, scheduler and configuration are **PARTIALLY REALISTIC**: plausible domain rules embedded in artificial stub-completion scenarios. Frames is **ARTIFICIAL as an incremental-decoder task** because its reference flattens the entire input and exercises no incremental state API. None establishes mature multi-session maintenance realism. Full per-family changes, dependencies, coverage and alternative interpretations are in [the realism audit](P2D_R_REALISM_AUDIT.md).

The current repositories have two synthetic commits, a stub implementation, callable-only public coverage, generic requests and repeated maintenance text. Histories do not arise from executed coding episodes. Five source variants are repeated conditions within a family; unique ASTs are not independent research samples. A normal design note or strong notebook may remove nearly all of the planted information gap. No comparison has measured that possibility.

[Information fairness](P2D_R_INFORMATION_FAIRNESS.md) specifies the four requested controls operationally and separates formation from restart information. The archive condition is already an accessible local file, not a measured external acquisition problem. Exact-text checks cannot establish semantic secrecy; source labels, event templates, conventions and shared author knowledge can leak information. The notebook and runtime must receive identical contemporaneous records, without free oracle-curated annotations. All arms keep normal Git and source rights.

[Oracle audit](P2D_R_ORACLE_AUDIT.md) identifies nine scoped findings. Most consequential: qualification chooses supplied named programs; arbitrary correct alternatives cannot enter the CLI; a fixed clarification key is supplied by the harness; protected-tree checks are optional and smoke does not apply patches to the repository; finite vectors can permit hardcoding; and sorted-key immutability comparison ignores dictionary order. The last comparison blind spot was confirmed with a data-only probe, not a newly executed candidate. Other hypothetical exploits are static arguments, not reproduced attacks. No oracle was modified.

[Expansion plan](P2D_R_EXPANSION_PLAN.md) proposes genuine multi-file maintenance, normal documentation/Git evolution, source counterfactuals, independently reviewed oracles, fully costed notebook/runtime controls and prospective family-clustered analysis. It deliberately does not invent a sample count, success floor, noninferiority margin or economic improvement threshold. Independent authors/reviewers have not been obtained. A disjoint pilot and stakeholder failure/cost tolerances must justify those choices before held-out work.

## Baseline and preservation

HEAD: `985df27b0744d68954b4ac54bdb3ae01dc59f12f`. The working tree was dirty at entry, as follows (folder entries use Git's normal collapsed display):

```text
 M README.md
 M docs/IMPLEMENTATION_ROADMAP.md
?? benchmarks/p2do/
?? docs/P2B_CASE_RESULTS.md
?? docs/P2B_REPORT.md
?? docs/P2C_HYPOTHESES.md
?? docs/P2C_NOVELTY_MATRIX.md
?? docs/P2C_P2D_PROTOCOL_PROPOSAL.md
?? docs/P2C_PRIOR_ART.md
?? docs/P2C_REPORT.md
?? docs/P2D_O_COST_MODEL.md
?? docs/P2D_O_ORACLES.md
?? docs/P2D_O_PROTOCOL.md
?? docs/P2D_O_REPORT.md
?? docs/P2D_O_WORKLOADS.md
?? src/episodic_coding/
?? tests/test_coding.py
```

No staging, commit, fetch, push or publication occurred. The current P2D-R user authorization governs this audit; historical phase stops in AGENTS.md do not authorize any implementation here. Existing P2B/P2C/P2D-O uncommitted documents were reviewed and preserved, including the disclosed P2D-O scheduler transport repair and subsequent syntax-error run. Earlier reports consistently distinguish local implementation gates from scientific success.

Read the P1A–P2D-O reports and inspected production storage/records/context/checkpoints, frozen benchmark policy/scoring/verification paths, and all coding corpus/worker/qualification/accounting/test definitions relevant to this audit. Source hashes are recorded per file in `.local/p2dr-20261123/before.json`. Canonical SHA-256 of its `src/` path-to-SHA256 submapping (UTF-8 JSON, sorted keys, separators comma/colon) is:

`a54cbab34d19450801eeb8c8142f6937d049130db436418ca2bf3347a4faec64`.

The preservation inventory contains 135 pre-existing files: 89 nonignored repository files plus 46 files in the prior P2A/P2B/P2D-O local evidence directories. It includes frozen fixtures, source, tests, failed logs, locks and result artifacts. No existing file was edited by P2D-R. New deliverables are exactly the five P2D_R Markdown documents; local audit evidence is ignored.

## Exact observed verification

```sh
mkdir -p .local/p2dr-20261123
PYTHONPATH=src python3 tests/run_offline.py > .local/p2dr-20261123/tests.log 2>&1
```

Observed:

```text
Ran 198 tests in 6.631s

OK
Network audit attempts: 0
```

**198 passed; zero failures, errors or skips.** This includes existing registered-fixture qualification tests; no new policy or arbitrary candidate was executed. Environment: Python 3.14.5, Clang 21.0.0, SQLite 3.53.4, macOS-27.0.1-arm64-arm-64bit-Mach-O. No package installation or cross-platform verification.

Verification used the existing functions exactly as follows:

```sh
PYTHONPATH=src python3 - <<'PYVERIFY'
from episodic_bench.runner import load, verify_freeze
from episodic_bench.campaign import audit, verify
from episodic_coding.corpus import audit as coding_audit
from episodic_coding.runtime import verify as coding_verify
m = load('.local/p2a-20261121/manifest.json')
print(verify_freeze(m))
print(audit(m)['hash'])
for r in ('run-1', 'run-2'):
    print(r, verify('.local/p2b-20261122/' + r, m))
print(coding_audit()[1])
for r in ('smoke-1', 'smoke-2'):
    print(r, coding_verify('.local/p2do-20261123/' + r))
PYVERIFY
```

Observed P2A lock `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33`; P2B lock `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055`; P2D-O registration `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b`. All checks returned successfully.

Both P2B runs returned 128 rows, five verified files, independent_rescore=True, 256 timing samples and hash `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`. Both P2D-O runs returned four cases, two verified files, agent_success=NOT_MEASURED and hash `a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529`. This rechecks stored evidence; no comparative campaign was rerun. P2D-O verification checks aggregate consistency/hashes, not independent execution of arbitrary patches.

The data-only oracle-comparison probe evaluated:

```python
json.dumps({'z': [], 'a': []}, sort_keys=True) == json.dumps({'a': [], 'z': []}, sort_keys=True)
```

Observed **True**. This is a demonstrated blind spot in that comparison, not a demonstrated admitted malicious program.

## Decision and next gate

Choose **B**, rather than A: a bounded comparative result would still measure a poorly specified artificial scenario, not establish useful episodic memory beyond ordinary notes. C is a prerequisite within the expansion plan, not an assertion that independent review has happened. D is premature: real deployment decisions can matter, but this corpus does not establish their frequency, recoverability or economics.

Next separately authorized scope should be versioned workload/oracle repair and independent realism/access review, before any baseline experiment. Preserve the current corpus and registrations as historical engineering fixtures. Require alternative correct patches, order-aware invariants where relevant, stronger hidden tests, genuine repository changes, measured writing costs and family-level design feasibility. If realistic session-only dependencies vanish under normal repository hygiene, or independent review cannot defend the task distribution, reconsider the research direction rather than weakening the repository/notebook controls.

No agent integration, new selector, dependency, model call, paid service or publication was introduced. Stop after P2D-R.

## Final documentation checks

```sh
PYTHONPATH=src python3 .local/p2dr-20261123/check_docs.py
```

Observed, exit 0:

```text
PASS: 135 preserved files; exactly 5 added audit documents; 94 text files; 212 local links; AST/whitespace/fences; git diff --check.
```

The script verifies every initial file hash, asserts the exact five-file addition set, checks local Markdown destinations, fences and whitespace, parses existing Python syntax and runs the Git whitespace check. It does not certify semantic link anchors or exhaustive scientific validity. Audit logs and the full per-file preservation/hash inventory are local under `.local/p2dr-20261123/`. No existing source, test, fixture, oracle, document or result was modified.
