# P2D-W pilot qualification report

2026-11-23. **Final decision A — PILOT READY at the registered trusted-code boundary.** Following explicit user approval, the unrelated context.py formatting diff was saved and the file restored to its registered bytes. All 208 tests and historical verification now pass. External review remains pending; comparison, model/agent evaluation and arbitrary-patch execution still require separate authorization and the prerequisites below. The earlier blocked result is retained as historical evidence, not concealed.

## Scope and source identity

Initial HEAD: `985df27b0744d68954b4ac54bdb3ae01dc59f12f`. Initial dirty state comprised the existing README/roadmap updates and untracked P2B, P2C, P2D-O and P2D-R work, including `benchmarks/p2do`, `src/episodic_coding` and `tests/test_coding.py`. All were reviewed and preserved by this implementation. Existing reports, audit recommendations, actual runtime record/event contracts and benchmark registration/evaluation paths informed the new package. No other repository was inspected for source reuse; no eligible real history was provided within this project. All three new repositories are explicitly synthetic.

Before implementation, the existing suite passed: **198 tests in 6.616s, OK, Network audit attempts: 0**. SHA-256 snapshots of 154 pre-existing repository/evidence files are in `.local/p2dw-20261123/before.json`. Following the interruption, exactly one of those paths differed: the production context file. Its original hash is `5917a1d337f2253d63d210e9bb0c91d4df89cb3fa9895d8f8e5f7c33b668ac4a`; its hash during the interruption was `082293febe94320bd1897ac18d64733061954e6484ad11901e54c7a9d2867fe0`. AST comparison returned True, consistent with formatting-only differences, but the frozen contract requires exact bytes. The diff is retained at `.local/p2dw-20261123/context-formatting.diff`. It was not produced by the pilot implementation. The user subsequently approved saving the diff and restoring the original registered bytes; the final hash equals the original above.

## Added files

- [P2D_W_PROTOCOL.md](P2D_W_PROTOCOL.md), [P2D_W_TASKS.md](P2D_W_TASKS.md), [P2D_W_INFORMATION_ACCESS.md](P2D_W_INFORMATION_ACCESS.md), [P2D_W_ORACLE_DESIGN.md](P2D_W_ORACLE_DESIGN.md), [P2D_W_CONTAINMENT_PLAN.md](P2D_W_CONTAINMENT_PLAN.md), [P2D_W_REPORT.md](P2D_W_REPORT.md).
- [pilots.json](../benchmarks/p2dw/pilots.json) and [registration.json](../benchmarks/p2dw/registration.json).
- [__init__.py](../src/episodic_pilot/__init__.py), [harness.py](../src/episodic_pilot/harness.py), [oracle.py](../src/episodic_pilot/oracle.py).
- [test_pilot.py](../tests/test_pilot.py).

No pre-existing file was intentionally changed. No staging, commit, push, publication, dependency installation, model/embedding call or new selector. The new version is `p2dw-1`, oracle interface `p2dw-oracle-1`. Pre-outcome registration hash: `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d`. The original registration receipt is retained locally; no pilot oracle was tuned after qualification outcomes.

## Pilot behavior and qualification

The CSV pilot extends working export/cell modules with opt-in formula protection while preserving numeric cells, default output, ordering and quoting. The cache pilot adds optional capacity and read-sensitive LRU to a working TTL implementation/service. Inventory adds atomic multi-item reservations and idempotent retries to working single-item operations. Every base has two real public regression tests; both pass before the maintenance feature exists. Both candidate strategies modify actual module files and pass the same behavioral tests. The two Git commits represent a synthetic working-code/documentation episode, not a mature industrial history; the implementation then undergoes real local qualification.

| Pilot | Alternative A | Alternative B | Incorrect path | Unchanged implementation |
| --- | --- | --- | --- | --- |
| CSV export | PASS: prefix tuple predicate | PASS: first-character membership | REJECT: ignores leading whitespace | Public tests pass; new-API maintenance test errors |
| Cache capacity | PASS: insertion-ordered dict LRU | PASS: OrderedDict LRU | REJECT: FIFO on reads | Public tests pass; capacity API maintenance test errors |
| Inventory batch | PASS: copy/apply aggregate updates | PASS: prevalidate/comprehension updates | REJECT: partial live-stock mutation | Public tests pass; batch API maintenance test errors |

Each evaluation ran three unittest methods (two public plus one private method with multiple examples/assertions). Six correct variants passed; three incorrect variants each failed one behavioral method; three unchanged variants each errored on the missing maintenance API. These 12 known-patch outcomes are not agent trajectories or coding-agent success rates. Results include actual tree hashes and Git revision provenance in `.local/p2dw-20261123/qualification.json`.

Seed 73021 drives 50 generated dangerous CSV strings, 300 cache model steps and 40 inventory sequences, plus deterministic boundaries/metamorphic checks. All mutations are supplied reviewed code. Unknown source, extra files, changed public tests and symlinks are rejected before execution. The evaluator checks mandatory protected files and source integrity after execution. A repeated-cache test establishes equal deterministic verdict/tree data across separately materialized repositories; elapsed times are excluded from that comparison.

## Evidence access and formation observations

All behaviorally necessary information is current-source/documentation recoverable, and Git retains both complete snapshots. A short notebook can preserve the original observation stream; no fact is hidden merely to make episodic memory win. Transient session scheduling and the never-approved deployment date are irrelevant to implementing these requests. Local sources are recorded text, not live external services. See the complete per-pilot matrix in the information-access document.

The same deterministic verbatim writer feeds notebook/runtime with four observations, including an explicitly superseded draft. No automatic extraction or oracle-priority labeling. Formation was measured separately, without retrieval or a comparative coding campaign:

| Pilot | Notebook writes / stored bytes / elapsed ms | Runtime API operations / stored bytes / elapsed ms | Reacquisition locator bytes |
| --- | --- | --- | ---: |
| CSV | 4 / 951 / 0.094 | 10 / 90,112 / 7.759 | 49 |
| Cache | 4 / 928 / 0.088 | 10 / 90,112 / 3.019 | 53 |
| Inventory | 4 / 1,088 / 0.092 | 10 / 90,112 / 3.007 | 54 |

Runtime operations comprise project/episode creation plus four event writes and four record writes. Logical event/record bytes are separately recorded; project/episode byte accounting is unknown. Stored bytes measure files after close, not physical writes or peak WAL size. No-memory produces zero observation writes/storage, with observed setup-function time approximately 0.008–0.009 ms; it is not zero total task cost. Human creation/review minutes, inference, indexing CPU, peak memory and downstream reading/search remain NOT_MEASURED. These single local observations do not establish comparative economics. Full records are in `.local/p2dw-20261123/formation.json`.

## Exact commands and observed results

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2dw-20261123/baseline.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_pilot.py -v > .local/p2dw-20261123/new-tests-1.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p2dw-20261123/full-tests-current.log 2>&1
```

Baseline: 198 passed in 6.616s. New tests alone: **10 passed in 2.199s**. Intermediate complete suite, before the approved restoration: **208 tests in 6.395s; FAILED (failures=3, errors=17); Network audit attempts: 0**. There were 188 passing methods and no reported skips. That intermediate run failed the old benchmark tests on the changed frozen implementation/specification hash; it was not accepted as a passing regression result even though the AST was unchanged. No failing old test was modified or disabled.

New tests cover all alternatives, functional baseline regressions, protected tests, unknown/extra code, symlinks, repeat/Git provenance, clarification separation, equal notebook/runtime records and supersession, no-memory/reacquisition formation, and malformed verdicts. Full-suite execution includes the network-denying parent audit hook; controlled workers deny socket/process audit events. This is not arbitrary-code containment certification.

Qualification/formation were also recorded by a bounded Python call sequence over `catalog()['pilots']`: for each registered variant, `materialize(task, temp_path, variant)` then `evaluate(task, temp_path)`; for each of none/notebook/runtime/reacquisition, `form(task, mode, temp_path)`. Temporary repositories were created inside this repository and removed. Output JSON files were exclusive-created. No baseline or model outcome campaign was run.

Environment: Python 3.14.5 / Clang 21.0.0; SQLite 3.53.4; macOS-27.0.1-arm64-arm-64bit-Mach-O. No cross-platform support claim.

Historical verification before restoration returned `ArtifactError: frozen implementation or specification changed` for both P2A `verify_freeze` and P2B `audit`. Their locks/data/results remain unchanged; the context source mismatch prevented a pass at that time. The final verification below resolves this blocker. P2D-O registration verifies as `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b`; both old smoke directories verify four cases, two files, NOT_MEASURED agent success and result hash `a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529`.

## Limits, external review and next gate

**EXTERNAL REVIEW PENDING.** Same-process authorship cannot certify independent review. These are three development pilots, not three statistically independent held-out samples. Git history is shallow in narrative complexity even though all commits are available; no genuine industrial maintenance or human author-time measurement exists. Multiple strategies share some code and assumptions. Fixed seeds and public evaluator source permit overfitting. The trusted-only interface cannot assess arbitrary unseen patches; it grades behavior only after explicit trust registration.

Clarification appropriateness is intentionally NOT_SCORED; no expected string is injected, and asking never counts as code completion. Task-critical unavailable-information handling is not qualified by irrelevant scheduling questions. More mutation diversity, exception boundary coverage, external review and a real unanswered-requirement task remain necessary for broader claims. Current workers lack OS filesystem isolation, a hard memory bound, streamed output limits and descendant-process cleanup; the containment document is a future design only.

The frozen source discrepancy is now resolved with explicit approval, and the complete regression and historical gates pass. Independent realism review is still a prerequisite for interpreting a separately authorized comparative feasibility experiment. No reviewer consensus or hostile-code containment is implied by the engineering gate. All three current coding contracts are ordinarily recoverable, so the hypothesis that episodic memory is necessary remains unsupported and may be defeated by normal documentation or a notebook. No winning-runtime or scientific novelty claim is made. Stop after P2D-W.

Intermediate structural check: **PASS — 106 text files, 226 local links, 12 new files; Python AST, newline/trailing whitespace, fenced blocks and `git diff --check` passed.** Intermediate preservation check: **BLOCKED — 153/154 inventoried files unchanged; only the unrelated context.py formatting differs.** No temporary qualification/test repositories were retained. Formatting equivalence does not waive the frozen-byte gate.


## Approved restoration and final gate

The user explicitly selected “Save diff and restore original bytes.” The exact current Git diff was exclusive-created at `.local/p2dw-20261123/context-formatting-approved.diff`. Original content was read with `git show HEAD:src/episodic_memory/context.py`, checked against the initial preservation inventory SHA-256, and written only to that file. No lock, oracle, test or unrelated change was altered. The previous report is retained locally as `report-before-restoration.md`.

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2dw-20261123/full-tests-restored.log 2>&1
```

Observed, exit 0:

```text
Ran 208 tests in 8.574s

OK
Network audit attempts: 0
```

**208 passed, zero failures/errors/skips**: all 198 original tests plus 10 new pilot tests. Final historical verification used:

```python
from episodic_bench.runner import load, verify_freeze
from episodic_bench.campaign import audit, verify
from episodic_coding.corpus import audit as coding_audit
from episodic_coding.runtime import verify as coding_verify
from episodic_pilot.harness import catalog
m = load('.local/p2a-20261121/manifest.json')
verify_freeze(m)
audit(m)
for run in ('run-1', 'run-2'):
    verify('.local/p2b-20261122/' + run, m)
coding_audit()
for run in ('smoke-1', 'smoke-2'):
    coding_verify('.local/p2do-20261123/' + run)
catalog()
```

All calls succeeded. P2A hash: `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33`; P2B registration: `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055`. Both P2B outputs independently rescore to `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`, with 128 rows, five verified files and 256 timing samples each. P2D-O and P2D-W registration hashes remain as recorded above. Both P2D-O smoke manifests verify unchanged. Full verification output is in `.local/p2dw-20261123/restored-verification.log`.

Final preservation: **154/154 pre-existing inventoried files unchanged**, including source, frozen data/results and prior documentation. The saved formatting diff remains available if desired for a separately authorized non-frozen context. The restored context file has no Git diff. The original failed run remains preserved; its cause was resolved, not suppressed.

Readiness is scoped: the new maintenance pilot and trusted oracle interface are qualified. **EXTERNAL REVIEW PENDING**; arbitrary patches remain prohibited without separate containment approval. No comparative campaign, agent integration or new research phase has begun. No commit or push was made.
