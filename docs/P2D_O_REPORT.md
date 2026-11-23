# P2D-O implementation and feasibility report

Date: 2026-11-23. Authorization: independent offline coding fixtures and executable oracle qualification only. No agent/model evaluation, selection policy or P1A–P2B change.

## Feasibility decision and design deviation

The 30-family proposal did not establish independence or power. Before implementing tasks, this phase registered a smaller feasibility corpus: six distinct computational families, two per train/dev/test split, each with five paired information-availability conditions. There are 30 conditions, **not 30 independent families**. Shared authorship and the source-availability apparatus do not justify statistical generalization. No success-floor, noninferiority margin or economic gain threshold was adopted from the proposal. Those remain future design decisions.

The first gate passed for building and qualifying this restricted corpus: independently written algorithms/invariants, full Git and repository access for every control, honest missing-information outcomes, and prospective resource limits. It did not establish realistic mature-repository task coverage. Initial repositories are small callable stubs with decision histories. This is an explicit limitation, not a claim to have completed a representative coding-agent benchmark.

## Baseline and preservation

HEAD `985df27b0744d68954b4ac54bdb3ae01dc59f12f`. Initial working tree had nine existing changed/untracked paths: README.md, docs/IMPLEMENTATION_ROADMAP.md, docs/P2B_CASE_RESULTS.md, docs/P2B_REPORT.md and the five P2C documents. These were reviewed and preserved. Historical AGENTS.md phase stop statements are superseded only by the current P2D-O authorization; no broader scope was inferred. No commits, remote changes or publication.

The P1A–P2C reports and current runtime/benchmark contracts were inspected. The baseline command was:

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2do-20261123/baseline-tests.log 2>&1
```

Observed: `Ran 172 tests in 4.637s; OK; Network audit attempts: 0`. All 172 passed unchanged. Python 3.14.5, SQLite 3.53.4, macOS-27.0.1-arm64-arm-64bit-Mach-O. Preservation inventory includes 87 pre-existing files: 75 nonignored files and 12 existing P2B result artifacts. The original freeze and both result sets were verified before implementation.

## Registration and disclosed correction

The protocol was written before task implementation. An exclusive local receipt at `.local/p2do-20261123/protocol-before-implementation.json` records its SHA-256. The static corpus, implementation, tests and four normative documents were then locked before new fixture outcomes, with original registration hash:

`59d26bcc4351d25000349b33dafdfaa06f3b9dcb9ebc2104f34292341bde6022`.

First qualification command:

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2do-20261123/qualification-1.log 2>&1
```

Observed: **197 tests, one failure**, 6.240s, zero network audit attempts. All 172 pre-existing tests passed. The new scheduler stale-implementation mutation unexpectedly passed because canonical JSON serialization sorted mapping keys before the worker ran. This destroyed the task's insertion-order input semantics. The transport was corrected to preserve mapping order; an explicit regression was added. No fixture, expected output, memory policy, baseline or budget was changed. Result-verifier malformed-input handling was also hardened before the second run. The original lock is retained at `.local/p2do-20261123/registration-original.json`; the failed log and pre-outcome receipt are retained. This is a disclosed harness repair, not a clean first-pass result or silent refreeze. Hash registration here is local and unsigned, not independent preregistration.

## Added files and interfaces

- [P2D_O_PROTOCOL.md](P2D_O_PROTOCOL.md): feasibility, access controls, registration and budgets.
- [P2D_O_WORKLOADS.md](P2D_O_WORKLOADS.md): six families, paired variants, provenance and visibility.
- [P2D_O_ORACLES.md](P2D_O_ORACLES.md): trusted checks, mutation cases, worker/containment limits.
- [P2D_O_COST_MODEL.md](P2D_O_COST_MODEL.md): exact logical-event accounting and unmeasured resources.
- [P2D_O_REPORT.md](P2D_O_REPORT.md): observed evidence and limitations.
- [corpus.json](../benchmarks/p2do/corpus.json), [registration.json](../benchmarks/p2do/registration.json): static versioned fixtures and pinning.
- [__init__.py](../src/episodic_coding/__init__.py), [corpus.py](../src/episodic_coding/corpus.py), [costs.py](../src/episodic_coding/costs.py), [runtime.py](../src/episodic_coding/runtime.py), [worker.py](../src/episodic_coding/worker.py), [__main__.py](../src/episodic_coding/__main__.py): separate offline package, no production runtime changes.
- [test_coding.py](../tests/test_coding.py): new qualification/regression tests discovered by the unchanged offline test runner.

CLI: `PYTHONPATH=src python3 -m episodic_coding audit`, `smoke --cases <1–4 train/dev IDs> --out <new directory>`, `verify --out <existing result directory>`. There is no campaign/model/arbitrary-code command. Internal APIs require trusted validated corpus objects; they are not a sandbox against a malicious caller replacing those objects.

## Independence, leakage and controls

Checks enforce six distinct ancestry/split identities, unique solution AST/test-vector hashes and fixed source-access assignments. Source-only contracts are absent from both current files and Git snapshots; counterfactual alternate decisions share the same repository view. Real Git reconstruction is tested through `git show HEAD~1:DESIGN.md`, with both commits present and no remote. Reacquisition files are available equally to all controls. Unavailable cases ask for a decision instead of grading a guessed hidden target.

These are structural and exact-text checks, not semantic leakage proof. Public tests cover only the declared callable API; weak initial coverage is disclosed. Current-repository and Git-recoverable controls are deliberately allowed to make episodic memory unnecessary. Notebook and existing retrieval controls are independently specified with equal observations and formation costs, but not competitively executed. No perfect priority labels or hindsight-required record list is supplied.

Trusted oracle vectors and reference programs never enter the materialized task tree. Fixed fault programs include stale semantics, implementation defects and caller mutation. Protected-file edits cannot pass. All six families' known fixtures, including assigned test families, are qualified by automated tests; this is author-visible oracle validation, not held-out agent evaluation. No new selection policy is implemented.

## Traceability

| Requirement | Automated evidence |
| --- | --- |
| Versioned reproducibility, family splits/ancestry | G01Corpus; G02Visibility.test_reproducible_git_and_bytes |
| Invalid/tampered/oversize fixture rejection | G01Corpus validation and registration mutation tests |
| Repository/Git/session/source parity and leakage | G02Visibility projection, actual Git, counterfactual, leak and absent-source tests |
| Executable expected outputs, constraint mutations | G03Oracles.test_good_and_all_declared_faults_every_family |
| Protected tests, unknown candidate, malformed verdict | G03Oracles protected-file, candidate and failure tests |
| Honest clarification | G03Oracles.test_honest_clarification_not_hidden_code_success |
| Exact logical cost, failed work/retry and limits | G04Cost |
| Child network denial, no actual network | G03Oracles.test_network_denial_in_actual_child; unchanged network-denying test runner |
| Smoke limits, no overwrite, independent verification | G05Commands |
| Existing runtime/frozen contracts | All 172 original tests and pre-existing byte/hash preservation |

## Limitations and next boundary

No memory-policy comparison, useful-agent-success estimate, model inference, token cost, cache behavior or scientific novelty result exists. Logical bytes are not physical disk I/O; human formation time, CPU, peak memory and currency are not measured. Fixed-script retry sequences are not adaptive agent repair. Partial infrastructure failures can leave incomplete output directories without completion manifests; they are invalid runs, not hidden successes or complete economic ledgers.

Finite vectors and known mutations do not prove correctness for arbitrary inputs. Restricted Python and audit hooks are not a hostile-agent sandbox. Workers execute registered synthetic sources only, with no hard RSS limit; arbitrary future patches require a separate containment design. Hashes are not authentication; a local owner can replace data and locks together. Tests do not establish cross-platform support. Same-author fixtures, six small kernels and two assigned test families are insufficient for claims of realistic generalization or statistical benefit.

The final verification and scoped readiness determination are recorded below. No agent evaluation is authorized by this report.

## Final observed verification

The second run encountered a missing closing parenthesis in newly hardened result validation: `Ran 173 tests in 4.482s; FAILED (errors=1); Network audit attempts: 0`. That represents 172 passing existing tests and one failed import of the new test module, not 173 executed behavioral tests. The broken repair lock (`19218772a01354b70fbb3f9b7b7e5553ff8b4df404269f5d74f027ba2674e3f7`) and log were retained. After the syntax correction, all new modules were AST-parsed before re-registration. The corpus and normative protocol remained unchanged throughout both repairs.

Final registration: `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b`.

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2do-20261123/qualification-3.log 2>&1
```

Observed output:

```text
Ran 198 tests in 6.262s

OK
Network audit attempts: 0
```

**198 passed, zero failures/errors/skips**: 172 original tests plus G01=5, G02=7, G03=7, G04=3, G05=4 (26 new). The synthetic child-network denial probe is separately expected to record one denied audit event; it does not open a socket or increase the parent runner's actual network-attempt count.

Exact bounded smoke and fresh-process verification commands, all successful:

```sh
PYTHONPATH=src python3 -m episodic_coding audit
PYTHONPATH=src python3 -m episodic_coding smoke --cases settlement-git,intervals-session,archive-archive,frames-absent --out .local/p2do-20261123/smoke-1
PYTHONPATH=src python3 -m episodic_coding smoke --cases settlement-git,intervals-session,archive-archive,frames-absent --out .local/p2do-20261123/smoke-2
PYTHONPATH=src python3 -m episodic_coding verify --out .local/p2do-20261123/smoke-1
PYTHONPATH=src python3 -m episodic_coding verify --out .local/p2do-20261123/smoke-2
```

Audit: six families, 30 conditions, final registration above. Each smoke and verify returned:

```json
{"agent_success": "NOT_MEASURED", "cases": 4, "files_verified": 2, "registration": "623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b", "result_hash": "a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529"}
```

Both deterministic results files are byte-identical: 14,317 bytes, file SHA-256 `0c8b73bd313e47de80bf4f0d95544b763c302ecc21ab4b94bc28aa97c5a5d95c`. The result hash above is canonical JSON without its file newline. Timing files vary and are independently completion-hashed. Verification checks counts/verdict consistency and cost-ledger totals; it does not rerun arbitrary patches or independently infer truth from a stored count. Separate smoke processes did rerun the registered fixtures.

| Smoke case | Logical operations | Charged logical bytes | Fixed-fixture outcomes per run |
| --- | ---: | ---: | --- |
| settlement-git | 29 | 8,008 | 1 good pass, 4 fault/stub failures |
| intervals-session | 29 | 20,804 | 1 good pass, 4 fault/stub failures |
| archive-archive | 30 | 21,405 | 1 good pass, 4 fault/stub failures |
| frames-absent | 20 | 3,554 | 1 unchanged clarification, 1 speculative-code rejection; code completion null |

Thus each run has 17 registered variant verdicts: three executable passes, twelve faulty executable failures, one clarification and one speculative-edit rejection. These are intended oracle outcomes, not policy success rates. No test-split case was selected by the smoke CLI.

Local worker timings include fresh Python-process startup and oracle execution, 15 samples per run: run 1 median **17.151 ms**, nearest-rank p95 **18.209 ms**; run 2 median **17.285 ms**, p95 **18.925 ms**. With 15 samples, nearest-rank p95 is the maximum. These small, warm-host observations are descriptive, not a performance claim. Git setup/verification and full-suite time are not included in those worker timings. No cache control or cross-platform latency result is established.

The corpus file is **350,642 bytes**; largest observation schedule under ordinary UTF-8 JSON encoding is **14,933 bytes**. Available Git is **2.49.0**. An in-memory `CREATE VIRTUAL TABLE probe USING fts5(text)` succeeded on SQLite 3.53.4. Python/macOS versions are recorded above. No dependencies were installed. There is no hard resident-memory bound; logical operation/request limits and controlled fixture programs constrain this scope only.

Preserved P2A lock: `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33`; P2B registration: `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055`. Both historical P2B result directories again verified 128 rows, five files, independent rescore true, 256 timing samples and result hash `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`. No P2B policy was rerun or tuned.

## Readiness determination

**READY for the registered P2D-O offline fixture/oracle qualification scope. NOT READY for agent evaluation or claims about useful memory or total task economics.** The original 30-family research design is not validated. The concrete next prerequisites are independent realism/leakage review, stronger mature-repository tasks and trusted test coverage, measured notebook formation rules, a powered family design, and a separate containment/authorization plan for any future agent. No passing offline gate grants that approval.

All additions remain local and uncommitted. No release, push, deployment, remote service, model integration or memory-selection policy was introduced. Stop after P2D-O.

## Final structural and preservation check

```sh
PYTHONPATH=src python3 .local/p2do-20261123/check_final.py
```

Observed, exit 0:

```text
PASS: 87 preserved files; 14 additions; 89 text files; 198 local links; 198 test methods; AST/whitespace/fences; no leftover task repositories; original protocol/corpus unchanged.
```

The check compares all prior SHA-256 values, verifies only runtime transport/verifier code and its new regression changed between original/final registrations, checks the pre-implementation protocol receipt, checks exact new-file count, local link destinations and Python syntax, verifies both smoke completion manifests and historical frozen artifacts, and runs `git diff --check`. Markdown anchor rendering, arbitrary-secret detection and hostile-owner authentication are not claimed. The final Git diff retains the nine pre-existing changes and adds only the 14 paths listed above. Local logs, receipts, scripts and smoke artifacts remain under the ignored `.local/p2do-20261123/` directory.
