# P2E-0 consolidation and memory-necessity report

2026-11-23. **Decision B — SIMPLE CONTROLS APPEAR SUFFICIENT.** Scoped trusted calibration is qualified; no agent/model experiment or exclusive episodic-information dependency is demonstrated. EXTERNAL REVIEW PENDING.

## Initial and consolidated Git state

Initial HEAD `985df27b0744d68954b4ac54bdb3ae01dc59f12f`, branch master (locally three commits ahead of origin/master; no fetch). Index was empty. Pending changes were the completed authorized phase artifacts:

```text
 M README.md
 M docs/IMPLEMENTATION_ROADMAP.md
?? benchmarks/p2do/
?? benchmarks/p2dw/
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
?? docs/P2D_R_EXPANSION_PLAN.md
?? docs/P2D_R_INFORMATION_FAIRNESS.md
?? docs/P2D_R_ORACLE_AUDIT.md
?? docs/P2D_R_REALISM_AUDIT.md
?? docs/P2D_R_REPORT.md
?? docs/P2D_W_CONTAINMENT_PLAN.md
?? docs/P2D_W_INFORMATION_ACCESS.md
?? docs/P2D_W_ORACLE_DESIGN.md
?? docs/P2D_W_PROTOCOL.md
?? docs/P2D_W_REPORT.md
?? docs/P2D_W_TASKS.md
?? src/episodic_coding/
?? src/episodic_pilot/
?? tests/test_coding.py
?? tests/test_pilot.py


```

AGENTS.md, all P2B–P2D-W reports and pending files were read/reviewed, including the intended README/roadmap diff. Source/data were parsed and a narrow credential-pattern scan passed; this is not proof of absence of all sensitive information. No unrelated staged change or mixed-purpose tracked edit was found. The context.py original SHA-256 was verified as `5917a1d337f2253d63d210e9bb0c91d4df89cb3fa9895d8f8e5f7c33b668ac4a`.

Created a new branch `research/episodic-memory-p2e` without overwriting any branch or commit. The sandbox initially rejected Git reference creation; it was repeated through the approved escalation mechanism. Git metadata writes used the authorized local approval path. No network Git operation occurred.

## Exact consolidation commits and file sets

Each set below was explicitly staged, checked with `git diff --cached --stat` and `git diff --cached --check`, and matched to the previously inspected files. No blanket add, ignored artifact, amend, squash, reset, fetch or push was used. These are the complete committed sets, in historical order.

### 94e50162a323d6e8087ceeba35a6604a196739a7

docs(research): finalize P2B baseline evaluation

```text
README.md
docs/IMPLEMENTATION_ROADMAP.md
docs/P2B_CASE_RESULTS.md
docs/P2B_REPORT.md
```

### 1a303a050f65e1ba5bb16bb84fbdd21b9e2cb943

docs(research): record P2C prior art and hypotheses

```text
docs/P2C_HYPOTHESES.md
docs/P2C_NOVELTY_MATRIX.md
docs/P2C_P2D_PROTOCOL_PROPOSAL.md
docs/P2C_PRIOR_ART.md
docs/P2C_REPORT.md
```

### 5dce6e1af2335767ad2768bebb2ab423edfd4b7d

test(research): add P2D-O offline coding fixtures

```text
benchmarks/p2do/corpus.json
benchmarks/p2do/registration.json
docs/P2D_O_COST_MODEL.md
docs/P2D_O_ORACLES.md
docs/P2D_O_PROTOCOL.md
docs/P2D_O_REPORT.md
docs/P2D_O_WORKLOADS.md
src/episodic_coding/__init__.py
src/episodic_coding/__main__.py
src/episodic_coding/corpus.py
src/episodic_coding/costs.py
src/episodic_coding/runtime.py
src/episodic_coding/worker.py
tests/test_coding.py
```

### 7149508f7e421c20b2f290c6d4a1850e3dab149d

docs(research): record P2D-R realism audit

```text
docs/P2D_R_EXPANSION_PLAN.md
docs/P2D_R_INFORMATION_FAIRNESS.md
docs/P2D_R_ORACLE_AUDIT.md
docs/P2D_R_REALISM_AUDIT.md
docs/P2D_R_REPORT.md
```

### f90a1de422b83bfb9e5806828944cd48e72e456f

test(research): add P2D-W maintenance pilots

```text
benchmarks/p2dw/pilots.json
benchmarks/p2dw/registration.json
docs/P2D_W_CONTAINMENT_PLAN.md
docs/P2D_W_INFORMATION_ACCESS.md
docs/P2D_W_ORACLE_DESIGN.md
docs/P2D_W_PROTOCOL.md
docs/P2D_W_REPORT.md
docs/P2D_W_TASKS.md
src/episodic_pilot/__init__.py
src/episodic_pilot/harness.py
src/episodic_pilot/oracle.py
tests/test_pilot.py
```

Consolidation HEAD: `f90a1de422b83bfb9e5806828944cd48e72e456f`. Worktree and index were clean after these five commits; no intended pending phase artifact was omitted. Historic phase-status text was retained as historical reporting rather than rewritten during consolidation.

## Verification evidence

Preflight command `PYTHONPATH=src python3 tests/run_offline.py`: **208 passed in 8.971s**, zero failures/errors/skips, network audit attempts 0. After consolidation:

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2e0-20261123/post-consolidation-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e0-20261123/verify_history.py
```

Observed **208 passed in 9.462s**, zero failures/errors/skips, network attempts 0; historical verifier calls all passed. Only after this gate was new pilot work begun.

The verification script invokes the actual existing functions: P2A `verify_freeze(load(manifest))`, P2B `audit` and both `verify` calls, P2D-O `audit` and both smoke `verify` calls, and P2D-W `catalog`. It additionally checks the restored context hash and the 12 stored P2D-W qualification outcomes; fresh P2D-W execution is covered by unchanged test_pilot. Registration/result values observed before and after consolidation, and again after new pilot tests:

| Reference | Verified value |
| --- | --- |
| P2A parent | `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33` |
| P2B registration | `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055` |
| Both P2B results | `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`; 128 rows, 5 verified files, independent rescore true, 256 timing samples per run |
| P2D-O registration | `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b` |
| Both P2D-O smoke results | `a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529`; 4 cases and 2 verified files per run |
| P2D-W registration | `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d`; 3 pilots, 6 correct / 3 incorrect / 3 unchanged stored outcomes |
| New p2e0-1 registration | `94091ebc328d03d5eae6fdbdc67303eef25925e9e232eeadda4b9746e614bfb9` |

New tests and final suite:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -p test_necessity.py -v > .local/p2e0-20261123/new-tests.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p2e0-20261123/final-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e0-20261123/verify_history.py > .local/p2e0-20261123/final-historical.log
```

Observed **8/8 new tests passed in 1.044s**; complete suite **216 passed in 9.613s**, zero failures/errors/skips, network audit attempts 0. New tests cover trusted alternatives, real Git/source availability, protected tests, unknown code rejection, reproducibility, matched formation/supersession, source equality and no-memory behavior. No test was rewritten to accommodate a failure and no registration repair was needed.

## Pilot and research evidence

The actual local context.py formatting incident shows that exact compatibility requirements matter, but Git and registered hashes already resolve it. The new exporter is a **synthetic calibration**, not that real incident replayed or real-world validation. It contains working wire/api modules, public tests, complete Git history and three described sessions. The older UTF-8 byte contract remains valid when a newer version permits ASCII escaping; bulk export must honor both.

Current source, DESIGN, README and Git make all behaviorally necessary facts available. The rejected draft is in original observations; approved scope is also documented. There is no task-critical session-only fact, deliberately removed evidence or legitimate source denied to a control. Original P2D-W CSV/cache/inventory pilots remain unchanged negative controls with sufficient ordinary documentation. See [information inventory](P2E_0_INFORMATION_DEPENDENCY.md) for origins, availability and the rejected artificial-gap rationale.

Qualification uses actual resulting repositories and mandatory protected-file checks. Source admission uses reviewed registered bytes for safety, while actual behavior decides success; there is no reference-AST grading. Two independently structured implementations pass the same checks. All workers remain inside the trusted-source boundary.

| Supplied candidate | Observed outcome | Meaning |
| --- | --- | --- |
| join | 3 methods pass | Correct concatenation, both versions |
| buffer | 3 methods pass | Alternative accumulation strategy accepted |
| stale_global_ascii | 1 behavioral failure, 2 public passes | Wrong scoped-supersession interpretation rejected |
| hardcoded | 1 behavioral failure, 2 public passes | Identified constant-output shortcut rejected |
| unchanged | 1 missing-interface error, 2 public passes | Working baseline remains valid but maintenance is absent |

Each private method contains generated/boundary/metamorphic assertions, not one example; generated examples are not independent tasks. Trusted calibration Git revision is `a9f91be1cf8410145c4ab6e4c4448f60a64bea4f`. Full tree hashes/verdicts are preserved in ignored `.local/p2e0-20261123/qualification.json`. No agent had to choose or write these patches. No adaptive repair, task-success rate or retrieval advantage was measured. Clarification is not executable completion; all requirements here are answerable from project evidence.

## Formation measurements and fairness

Four original observations are delivered equally to notebook and runtime, without oracle-required IDs or importance labels. Explicit supersession replaces the global-migration draft only; it does not retire the durable version-1 requirement. D can read exactly the same transcript available legitimately to other controls. No automatic extraction or inference runs.

| Condition | Recorded operations | Retained bytes | Local elapsed ms |
| --- | ---: | ---: | ---: |
| Repository only | 0 observation writes | 0 | 0.023458 |
| Notebook | 4 append writes | 766 | 0.118500 |
| Runtime | 2 metadata creations + 4 events + 4 records | 90,112 | 7.295750 |
| Reacquisition | 1 local transcript read/copy | 770 | 0.114417 |

All source digests equal `a1a082fe0272decfc0f2f9ffa48d6df147f67f4a00ea0cd9443f63bc9789da16`. Logical text bytes and operations are in `.local/p2e0-20261123/formation.json`. Unknown metadata write bytes are null. Physical I/O, human writing/review effort, search, retrieval, reader retries and inference are NOT_MEASURED, not zero. These single local setup measurements cannot establish total cost per successful task or economic superiority. Runtime storage includes SQLite schema overhead; it is not a memory-efficiency comparison.

## Limitations, adversarial review and decision

**B — SIMPLE CONTROLS APPEAR SUFFICIENT.** The constructed compatibility dependency is concrete, but no exclusive episodic-information need survives normal repository access. A short notebook preserves the same observations; better instructions/design notes may be sufficient. Search time and reader behavior are unmeasured, so this is not a measured notebook victory. The next investment should be validating a realistic need and strong simple controls, not developing another selector by default.

EXTERNAL REVIEW PENDING. One authored calibration, short synthetic history, known seeds, shared implementation assumptions and limited mutation coverage do not support generalization. The snapshot/worker restrictions are not hostile-code containment: no OS filesystem isolation, hard RSS cap or streaming output bound. Arbitrary patches remain prohibited. Reviewers must assess leakage, source sufficiency and relevance of the compatibility contract before any model experiment. See [review packet](P2E_0_EXTERNAL_REVIEW_PACKET.md).

New artifacts comprise five P2E_0 documents, benchmarks/p2e0/scenario.json and registration.json, src/episodic_necessity/__init__.py and pilot.py, and tests/test_necessity.py. No pre-existing file is changed by this research package. Original local evidence is ignored and not staged.

## Final commit and next authorization gate

The separate final local commit has message `research: add P2E-0 memory necessity pilot` and contains exactly those ten new files. Its parent is the consolidation HEAD above; no amend/squash or extra report-only commit is required. A commit cannot embed its own SHA in its contents. Resolve the final report-containing HEAD with `git log -1 --format=%H -- docs/P2E_0_PILOT_REPORT.md`; the exact SHA and observed final worktree status are returned in the final response and local commit receipt after creation.

Final branch: `research/episodic-memory-p2e`. After staged-file audit and successful verification, only the ten new files are committed, with a post-commit historical/preservation check and worktree inspection. No remote operation. Next scope requires separate authorization: independent realism/access review and a prospectively costed simple-control feasibility design; any agent/model experiment additionally requires scaffold/provider/exposure/budget and containment approval. Stop after P2E-0.

Final structural verification command: `PYTHONPATH=src python3 .local/p2e0-20261123/check_final.py`. Observed: **PASS — 179 preserved files, 116 text files, 234 local links, ten new phase files; AST/whitespace/fences/narrow credential scan**. A missing Markdown closing fence in the draft report was corrected before staging; no registered source or oracle changed. The preservation inventory includes original ignored historical evidence as well as repository files. These checks are not semantic secrecy or scientific-validity guarantees.
