# P2E-1 real-world information recovery audit

Completed 2026-11-24, Australia/Perth. **D — INSUFFICIENT REAL-WORLD EVIDENCE.** The audit identifies genuine local development incidents but no source-complete demonstration that unavailable historical information caused a coding failure. No experiment or additional memory infrastructure is justified by these observations alone. **EXTERNAL REVIEW PENDING.**

## Scope, revision and changes

Read AGENTS.md, the [P2E-0 report](P2E_0_PILOT_REPORT.md), prior phase reports and relevant runtime, benchmark and test implementations. Inspected only this repository, its Git history and existing ignored research records. No personal transcript archive, external account or other repository was accessed. Later explicit P2E-1 authorization governs this audit; historical phase-stop text was preserved.

Initial branch: `research/episodic-memory-p2e`. Initial HEAD and exact final P2E-0 commit: **`f5100839464a20934244b497135e95250f630ea0`**, recorded 2026-11-23T17:13:43+08:00. Initial index/worktree clean, with no nonignored untracked files. Ignored `.local` evidence was inventoried separately rather than mistaken for an empty workspace. Final HEAD is unchanged; the four deliverables remain new, uncommitted files. No commit, push or publication was performed.

Only these four nonignored files were added:

| File | Purpose |
| --- | --- |
| [P2E_1_REAL_EPISODES.md](P2E_1_REAL_EPISODES.md) | Original-source references, chronological limits, commits, consequences and 18 source-byte hashes; review packet |
| [P2E_1_RECOVERABILITY_MATRIX.md](P2E_1_RECOVERABILITY_MATRIX.md) | Information locations, failure classifications and strong simple controls |
| [P2E_1_COST_EVALUATION_PLAN.md](P2E_1_COST_EVALUATION_PLAN.md) | Prospective fair-access and full-cost design, with unmeasured quantities explicit |
| P2E_1_REPORT.md | Observed verification, scientific decision and unresolved evidence needs |

Ignored audit helpers/inventory were created under `.local/p2e1-20261124/` only: `before.json`, `verification.log`, `verify_history.py`, and `check_docs.py`. These are local inspection aids, not new benchmark/runtime functionality. No existing source, test, fixture, truth label, lock, report or historical log was edited.

## Findings and stop/go

| Candidate | Observation | Historical-information conclusion |
| --- | --- | --- |
| E1 frozen context formatting | Saved formatting diff, failing registered-byte checks and passing restored run corroborate a real verification blockage | Original bytes/rule remained in Git and the protocol. Originating edit/actor reasoning is missing; forgetting is not established. |
| E2 scheduler worker order | Original qualification logs show stale acceptance, a syntax-error repair and later passing regression | Actual harness debugging, not a real instance of the synthetic scheduler story. No evidence shows previously known information was lost; original intermediate source/reasoning is incomplete. |
| E3 P2B scope extension | Committed separate campaign preserves the frozen parent guard | Successful documented continuity. Repository instructions/history expose the required distinction; no harmful supersession is observed. |
| E4 schema-prefix validation | Report recounts a LIKE/GLOB correction; current regression exists | Report-only lead. Original failure and prior-knowledge evidence required; not a validated memory case. |

No candidate demonstrates a memory-formation, retrieval, context-budget or supersession failure. This is an evidence assessment, not proof such failures never happened. Current source/tests are not granted retrospectively to a control when they were created by the repair. No real contemporaneous notebook was identified; proposed notebook effects remain hypothetical. Audit searches informed by later reports are not unbiased retrieval-cost measurements.

Why **D**: actual incident occurrence is better supported than historical-memory causation. **A** would require original decision-time evidence tying a necessary historical fact to the later task. **B** remains a possible future recovery-efficiency question, but no cost trace establishes difficult rediscovery here. **C** is consistent with the visible repository contracts, but these incomplete, same-project observations do not establish general sufficiency of simple controls. Missing session evidence cannot be replaced with another synthetic story. P2E-0 used a different letter mapping; its “B — SIMPLE CONTROLS APPEAR SUFFICIENT” is retained as historical reporting, not this phase's decision B.

The next permitted recommendation is provenance review: obtain explicitly authorized original source/command evidence for E1/E2, or independently sourced real cases with decision-time chronology. The packet identifies exactly what to request and how to check it. No source collection, experiment or independent review was performed. Ignored original logs are not distributed by a Git checkout; an external reviewer needs an approved evidence export. The packet is prepared for review with that availability limitation explicit.

## Observed verification

Environment observed locally: Python **3.14.5**, Clang 21.0.0; `platform.platform()` = `macOS-27.0.1-arm64-arm-64bit-Mach-O`; SQLite **3.53.4**. These are execution-environment observations, not a claim of portability across versions. Existing tests exercise SQLite/FTS5 capabilities.

The unchanged full suite was executed once in this phase:

```sh
PYTHONPATH=src python3 tests/run_offline.py
```

```text
Ran 216 tests in 9.648s
OK
Network audit attempts: 0
```

Exit 0; 216 passed, zero failures/errors/skips. Output was observed directly in the command result, not saved as a new test log. Prior-phase durations quoted in the episode packet are historical observations, not reruns. No dummy runtime tests were added for documentation changes.

Historical verification was first executed through an inline Python invocation and recorded in `.local/p2e1-20261124/verification.log`; the same checks were then made reproducible in a local helper and executed successfully:

```sh
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py
```

The helper calls existing `verify_freeze(load(manifest))`, P2B `audit` and both stored-run `verify` calls, P2D-O `audit` and both stored-smoke `verify` calls, P2D-W `catalog`, and P2E-0 `load`. These validate registered bytes and stored artifacts; they do not run a new campaign. P2B verification independently recomputes scores from stored outputs. Results:

| Check | Observed value/result |
| --- | --- |
| P2A protocol | `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33` |
| P2B registration | `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055` |
| Each P2B run | `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`; 128 rows, 5 files verified, independent_rescore=True, 256 stored timing samples |
| P2D-O registration | `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b` |
| Each P2D-O smoke | `a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529`; 4 cases, 2 files verified, agent_success=NOT_MEASURED |
| P2D-W registration | `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d`; 3 pilots |
| P2E-0 registration | `94091ebc328d03d5eae6fdbdc67303eef25925e9e232eeadda4b9746e614bfb9`; version p2e0-1 |

P2C and P2D-R are documentary phases without independent executable registration locks. Their committed documents, plus P1 reports/source and prior ignored evidence, are covered by byte-preservation checks. Hash agreement does not independently validate the research design, authentic source timing or completeness. Full test coverage of registered P2D-W/P2E-0 fixtures is existing regression verification, not agent evaluation.

Git/provenance inspection included these exact commands:

```sh
git status --short
git status --porcelain=v1 --untracked-files=all
git branch --show-current
git rev-parse HEAD
git log -12 --format='%H %aI %s'
```

Source/log inspection used `rg`, `cat`, `sed`, and Python file/hash reads within the repository. Two report-path guesses (`docs/P2E_0_REPORT.md`, `docs/P2E0_REPORT.md`) and a lock-path guess (`benchmarks/protocol.lock.json`) returned file-not-found; enumeration resolved them to `docs/P2E_0_PILOT_REPORT.md` and `benchmarks/protocol.json`. These were navigation errors, not failed verification gates or missing historical artifacts.

Final structural commands:

```sh
python3 .local/p2e1-20261124/check_docs.py
git diff --check
git status --porcelain=v1 --untracked-files=all
```

The structural check verifies all 207 inventoried pre-existing file hashes, all local links and fences in the four documents, source-register hashes, whitespace, unchanged HEAD/index/tracked state and exactly the four new nonignored files. This includes explicit checks of untracked documents, which `git diff --check` alone would omit. Observed output:

```text
PASS: 207 preserved files; 4 new documents; 20 local links; 18 source hashes; fences/whitespace/Git scope checked
Preservation inventory: 116 repository files, 91 prior local evidence files
```

`git diff --check` exited 0 without output. Final porcelain status lists exactly the four deliverables with `??`, no tracked or staged edits. The scientific evidence limitations below remain unresolved despite these passing checks.

## Limits and completion gate

Original actor/session evidence, exact incident times, original E2 broken source, real notebook formation, human effort, inference tokens, retrieval costs, repeated-work causation and total cost per successful task are **NOT_MEASURED** or **SOURCE EVIDENCE REQUIRED**, as appropriate. No inference spend or remote service call was made. Test-suite seconds are not an economic comparison. Several incidents share one repository and research workflow, so neither test count nor repair attempts establish independent sample size.

Documentation/audit completion is separate from research readiness. **NOT READY for a real-world memory-necessity experiment on these candidates.** No runtime feature, synthetic task, selector, agent scaffold or experiment is added. Stop after P2E-1; future work requires separate authorization and the evidence gate in the prospective plan.
