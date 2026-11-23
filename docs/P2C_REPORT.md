# P2C report — prior art and research readiness

Date: 2026-11-22. Scope: documentation, primary-literature review, existing-test execution and frozen-artifact verification only. **Decision B: narrow the problem to a better-defined gap.** No scientific novelty or improvement in coding-task economics is established. P2C is complete; P2D has not begun.

## Decision and research findings

The defensible next question is whether legitimate, cheap selection-time information improves executable multi-session coding outcomes beyond ordinary repository search and a simple scoped notebook, after charging formation, reconstruction and failed work. First test whether episodic memory is needed at all. Do not assume a new selector is the answer.

The existing project provides useful transactional storage, explicit record/source contracts, lexical retrieval, deterministic assembly and restart recovery. Inspection confirms that B3 uses B2's lexical ranking; it adds assembly behavior rather than a distinct retrieval algorithm. The runtime has no learned utility estimator, automatic writer, semantic retriever, coding agent or full inference-cost experiment. Tests establish scoped implementation behavior, not scientific novelty or end-to-end task success.

The [primary-source register](P2C_PRIOR_ART.md) covers every requested system and additional relevant work, with bibliographies, inspected sources, mechanisms, oracles, limitations and confidence. The closest overlaps include [MERIT cost-aware evaluation](https://arxiv.org/html/2609.05441v1), [task-conditioned utility](https://arxiv.org/html/2611.03930v1) and [REM coding-agent memory](https://arxiv.org/html/2610.27377v1). These overlap with the broad framing, so persistence, task-conditioned utility, cost accounting and failure-triggered recall cannot be presented as original ideas here. Their published results were not reproduced. Source inspection is not empirical verification.

The [capability matrix](P2C_NOVELTY_MATRIX.md) separates standard engineering, simplified established methods, absent capabilities, candidate evidence contributions and unsupported claims. A possible contribution is a well-controlled result under a narrow information/resource restriction. This remains a hypothesis, not a discovered gap or novelty certification.

### Objections and reversal conditions

- The local/no-selection-model restriction may be an engineering preference rather than a scientifically useful distinction. Reverse toward A only after a clearly differentiated mechanism and independent, full-cost results defeat strong existing controls under an agreed success floor.
- Perfect caller labels or contrived hidden facts could manufacture memory value. Audit realistic metadata availability and recoverability; a notebook or ordinary search must be allowed to win.
- Existing work may already answer the narrowed question. Choose C if pinned replication is necessary to resolve that overlap before new development. Bibliographic anomalies and unavailable implementation details must be resolved before publication-level comparisons.
- New independent task construction and adequate power may be too expensive. Choose D if credible workloads show no practical advantage over simple controls, or if the proposed restrictions have no useful deployment motivation. A wide confidence interval alone is inconclusive, not proof that memory has no value.

## Repository baseline and scope preservation

Observed HEAD: `985df27b0744d68954b4ac54bdb3ae01dc59f12f` — `Register fixed P2B campaign and descriptive analysis before evaluation`. Branch: `master`, three commits ahead of the locally recorded `origin/master`. No fetch was performed, so this does not assert the current remote state. No commit, staging, push or publication was performed during P2C.

Initial status was **not clean**, with exactly these pre-existing changes:

```text
 M README.md
 M docs/IMPLEMENTATION_ROADMAP.md
?? docs/P2B_CASE_RESULTS.md
?? docs/P2B_REPORT.md
```

These P2B documents/updates were reviewed and preserved byte-for-byte. They describe completed P2B evidence and distinguish evidence recall from agent success. Historical phase-only instructions remain historical; the current user authorization permits P2C only. No historical/frozen document was rewritten to imply a different experiment.

Files created by P2C, and the only new nonignored repository files:

| File | Purpose |
| --- | --- |
| [P2C_PRIOR_ART.md](P2C_PRIOR_ART.md) | Primary-source evidence and verification limitations. |
| [P2C_NOVELTY_MATRIX.md](P2C_NOVELTY_MATRIX.md) | Capability comparison and classified P2B failure interpretations. |
| [P2C_HYPOTHESES.md](P2C_HYPOTHESES.md) | Four competing hypotheses, falsification and six-axis ranking. |
| [P2C_P2D_PROTOCOL_PROPOSAL.md](P2C_P2D_PROTOCOL_PROPOSAL.md) | New-workload, oracle, cost and statistical design; not authorized for execution. |
| [P2C_REPORT.md](P2C_REPORT.md) | Decision and observed verification evidence. |

Final Git status consists of the four initial entries above plus these five untracked documents. An ignored local verification directory, `.local/p2c-20261122/`, holds the test log, initial SHA-256 inventory, review inventory and check evidence. It is not a published research dataset. The preservation check covers 82 pre-existing files: 70 nonignored repository files plus all 12 files in the two prior campaign result directories. Production code, tests, fixtures, locks, frozen specification and existing results are unchanged.

## Existing evidence and failure interpretation

Read the architecture, requirements, research hypotheses, benchmark protocol, roadmap, failure model and P1A–P2B reports, including the uncommitted P2B report and 128-row case appendix. Inspected the relevant storage/records/assembly/checkpoint implementation and benchmark generation, validation, policy, scoring, execution, campaign and test contracts. The local review inventory records 42 existing Markdown documents/Python source modules; this is a review inventory, not proof of exhaustive correctness.

| Frozen observation | Interpretation |
| --- | --- |
| B2/B3 recall 24/32 on 30 common-applicable cases; macro 5/7 | Shared lexical policy and different packing, not distinct retrieval algorithms. Macro excludes two undefined cases. |
| Held-out B2/B3 recall 12/20; macro 1/2 | 18 horizon conditions in nine families, 16 defined case recalls. Not coding-task success. |
| lexical_gap and lexical_trap omit required m000 | Literal matching cannot find nonmatching evidence; distractor relevance and candidate generation are distinct. Established semantic/hybrid methods are alternatives, not demonstrated fixes here. |
| crowded-80 required rank 81, cap 50 | Candidate exclusion: 31/81 matches lie beyond the cap. More candidate work has cost. |
| crowded-8 B3 packs no records, 553/600 bytes | Native omission metadata and greedy packing consume the budget. |
| crowded-80 B3 requires 2357 bytes against 600, without pins | Implementation-specific envelope overflow. Frozen behavior was not repaired or rescored away. |
| B0/B1 common recall each 13/32; B0 overflow 17/30 | Full-history/recency limitations under this early-evidence workload; not a general ranking of memory approaches. |
| absent evidence: 0/1 per case for every arm | Unobserved information cannot be faithfully recovered by selection. |

The matrix classifies each failure as an established mechanism problem, known trade-off, implementation-specific behavior, or a potentially open question only under additional restrictions. No failure alone establishes originality. Recovery observations (2/2 shared dev cases per baseline) and determinism (122/122 applicable repetition pairs) remain engineering evidence. No new held-out policy executions, tuning or selective reruns occurred in P2C; existing outputs were independently rescored and verified.

## Ranked hypotheses and proposed next gate

| Priority | Hypothesis | Why investigate in this order |
| --- | --- | --- |
| 1 | H3: ordinary repository state dominates memory utility | Establish necessity and expose leaks/reconstructable information before adding complexity. |
| 2 | H0: a simple scoped notebook is sufficient | Deliberately strong, cheap alternative; no algorithmic novelty claimed. |
| 3 | H1: cheap observable omission-risk signals add value | Narrow candidate with low novelty confidence and substantial calibration/overfitting risk. |
| 4 | H2: deferred source reacquisition wins | Competing known approach; charge failed attempts and rereads. |

The full hypothesis document ranks novelty confidence, technical feasibility, evaluation tractability, potential benefit, overfitting risk and validation cost. Proposed P2D starts with **P2D-O**, a separately authorized offline workload/oracle gate using fixed scripts, not a coding agent or model. It proposes 30 new independently authored families (6 train, 6 dev, 18 held-out), clustered paired analysis, executable trusted tests, source-availability controls and full operation accounting. Counts, thresholds and budgets are proposals requiring prospective approval and feasibility/power review; they are not frozen or empirically justified by P2B.

Next gate: explicit approval of P2D-O scope, realistic family independence, oracle/visibility rules, budgets and registration. Do not implement selectors, import agent frameworks, construct tasks or start experiments under P2C. Future model work additionally requires provider/model/scaffold and exposure approval, verified rates and currency/token/call/retry/time caps. **Ready for review of that offline proposal; not ready for a novelty claim or paid/model experiment.**

## Exact verification commands and results

Commands were executed from the repository root. Initial inspection used `git status --short`, `git status -sb`, `git log -1 --format='%H%n%s'`, file reads and `rg` searches. A mistyped discovery glob `src/episodic_memory_benchmarks/*.py` and a guessed `benchmarks/p2b_campaign.lock.json` path failed; the actual package `src/episodic_bench` and existing verifier were then used. These read-only lookup errors changed nothing and are not test failures.

The requested complete existing offline suite was rerun unchanged:

```sh
mkdir -p .local/p2c-20261122
PYTHONPATH=src python3 tests/run_offline.py > .local/p2c-20261122/tests.log 2>&1
p2c_exit=$?
tail -n 6 .local/p2c-20261122/tests.log
exit $p2c_exit
```

Observed output, exit 0:

```text
----------------------------------------------------------------------
Ran 172 tests in 4.540s

OK
Network audit attempts: 0
```

**172 passed, 0 failures, 0 errors, 0 skips:** 39 P1A + 36 P1B + 26 P1C + 32 P1D + 26 P2A + 13 P2B. No new dummy tests were added for documentation.

The existing verifier was called both through its Python functions and these independent CLI processes:

```sh
PYTHONPATH=src python3 -m episodic_bench.campaign audit --manifest .local/p2a-20261121/manifest.json
PYTHONPATH=src python3 -m episodic_bench.campaign verify --manifest .local/p2a-20261121/manifest.json --out .local/p2b-20261122/run-1
PYTHONPATH=src python3 -m episodic_bench.campaign verify --manifest .local/p2a-20261121/manifest.json --out .local/p2b-20261122/run-2
```

Audit output (exit 0):

```json
{"campaign_hash": "3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055", "cases": 32, "parent_protocol_hash": "1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33"}
```

Both verify processes returned the same output (exit 0 each):

```json
{"files_verified": 5, "independent_rescore": true, "result_hash": "4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359", "rows": 128, "timing_samples": 256}
```

Dataset hash: `c2aadb2eaebfa871ff3e208d5c6accf2d894e381dafb46e090236c15efc287cb`. Parent/campaign checks cover the existing frozen specification and implementation locks; neither was regenerated. Both runs' results, analysis and metrics exports remain byte-identical across runs. Variable timing/observation files are separately manifest-verified, not asserted identical. Verification rescores stored outputs; it does not independently prove policy correctness or rerun the original campaign.

Environment probe executed:

```sh
python3 - <<'PY'
import platform, sqlite3, sys
print(sys.version)
print(platform.platform())
print('SQLite', sqlite3.sqlite_version)
c = sqlite3.connect(':memory:')
c.execute('create virtual table capability_probe using fts5(text)')
print('FTS5 creation: PASS')
PY
```

Observed: Python 3.14.5, Clang 21.0.0; `macOS-27.0.1-arm64-arm-64bit-Mach-O`; SQLite 3.53.4; `FTS5 creation: PASS`, exit 0. This establishes this environment only.

Final preservation/structural command:

```sh
PYTHONPATH=src python3 .local/p2c-20261122/check_docs.py
```

Observed output, exit 0:

```text
Dataset: c2aadb2eaebfa871ff3e208d5c6accf2d894e381dafb46e090236c15efc287cb
Parent: 1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33
Campaign: 3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055
run-1 {'result_hash': '4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359', 'rows': 128, 'files_verified': 5, 'independent_rescore': True, 'timing_samples': 256}
run-2 {'result_hash': '4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359', 'rows': 128, 'files_verified': 5, 'independent_rescore': True, 'timing_samples': 256}
PASS: 82 preserved files; 75 text files; 175 local links; 172 test methods; exactly 5 new P2C documents; frozen locks and both manifests; deterministic exports identical; git diff --check.
```

The local check script compares every `before.json` SHA-256 against current bytes; asserts the Git nonignored file-set delta is exactly the five P2C documents; checks nonempty text ends in newline, no trailing whitespace, paired Markdown fences and existing in-repository local-link destinations; counts unchanged test methods through Python AST; calls the existing freeze/audit/verify functions; byte-compares the three deterministic exports; and executes `git diff --check`. Its first exploratory version rejected the existing empty `py.typed` marker because it required a newline for empty files. The checker was corrected to allow empty files; no repository content was changed to satisfy it. Markdown anchor rendering and exhaustive external-link availability are not covered. Primary external sources were inspected separately, not treated as immutable artifacts.

## Limitations and unresolved questions

- No agent/model task success, full inference economics, selector benefit or external baseline comparison was measured. Offline scripts in a later phase cannot answer these by themselves.
- Literature coverage is bounded. Living docs/preprints and abstract-only entries are labeled; licenses, implementation pins, released trace agreement and independent reproduction remain unverified. R09/R12 display identifier/date inconsistencies; R10's project/preprint dates differ. Resolve provenance before publication, rather than inventing corrections.
- Strong hybrid/reranking and consolidation baselines are absent locally. Not running them cannot support superiority. A future implementation/dependency plan requires separate scope approval.
- Cheap observable predictors of omission harm may not exist. Joint obligations complicate per-record utility, and perfect caller labels can leak the desired answer. Formation labor is part of the cost.
- New family independence, realistic information loss, trusted oracle coverage and adequate clustered power remain design risks. The proposed success thresholds require stakeholder acceptance; they are not universal correctness standards.
- Existing fingerprints and hashes do not authenticate truth; process crashes do not establish power-loss durability; FTS statistics are not strict statistical tenant isolation. No stronger claims are introduced.

No packages, paid services, model calls, embedding services, production changes, deployment or remote modifications were used. Public primary-source browsing was performed for the authorized literature review. **Stop after P2C; the next phase requires separate authorization.**
