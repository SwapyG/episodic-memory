# P5C-F — feasibility assessment

2026-12-08, Australia/Perth. **NOT READY — REMEDIATION REQUIRED.** The
repository contains a locally tested memory runtime and useful offline research
building blocks. It does not yet contain a qualified independent real-episode
corpus, complete observation of agent/tool paths, proven arm isolation, an
independent P5C oracle set, registered analysis, or an authorized economic
budget. The present audit executes no P5C trial and does not reopen P5B/P4C.
Owner consent is not evidence of enforced isolation. The only additional money
authorized in this assessment is AUD $0; no paid call or purchase was made.

## Evidence standard and historical state

Labels may coexist: **IMPLEMENTED** means source exists; **LOCALLY TESTED**
means named tests or local receipts exercise the specified scope;
**INDEPENDENTLY VERIFIED** requires verification by an independent party, not
this controller rechecking its own files; **PARTIALLY VERIFIED** means limited
evidence with stated gaps; **PROPOSED / NOT IMPLEMENTED / NOT MEASURED /
BLOCKED / UNKNOWN** retain their ordinary meaning. None implies production
readiness or universal correctness. No independent external review of the
P5C corpus, instrumentation or proposed comparison was found.

| Capability / historical phase | Status | Evidence and qualification |
| --- | --- | --- |
| P1A–P1D SQLite, records, byte budgets, recovery | IMPLEMENTED, LOCALLY TESTED, PARTIALLY VERIFIED | `src/episodic_memory/{store,records,context,checkpoints}.py`, `tests/test_{foundation,transactions,records,retrieval,context,checkpoints}.py`; targeted transactional/process tests do not certify every OS, disk or failure |
| P2A/P2B baseline evaluation | IMPLEMENTED, LOCALLY TESTED | [P2A report](P2A_REPORT.md), [P2B report](P2B_REPORT.md); frozen synthetic evidence metrics are not real agent-success measures |
| P2D-O/W coding fixtures | IMPLEMENTED, LOCALLY TESTED; real-world validity PARTIALLY VERIFIED | [P2D-W report](P2D_W_REPORT.md); synthetic fixtures and oracle rehabilitation are not independent authentic episodes |
| P2E-1/2/3 source/trace audit | PARTIALLY VERIFIED; authentic export BLOCKED | [episode register](P2E_1_REAL_EPISODES.md), [trace report](P2E_2_REPORT.md), [research decision](P2E_3_RESEARCH_DECISION.md); source-complete independent cases and original exports missing |
| P3B-FINAL live memory continuity | LOCALLY TESTED, PARTIALLY VERIFIED | [report](P3B_FINAL_AGENT_ACCEPTANCE.md) documents two PIDs, retrieval/resume before agent-written code and tests; no independent external review, causality or necessity established |
| P4A paired README work | LOCALLY TESTED, PARTIALLY VERIFIED | [report](P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md): one task, both conditions succeeded, ordinary reports recovered facts; no coding-effectiveness or economic conclusion |
| P4C comparison feasibility | BLOCKED and CLOSED | [P4C v2](P4C_V2_FEASIBILITY_DECISION.md): prior native test exposed synthetic sibling/private-store canaries; hard token/currency admission unestablished. Does not prove every modern profile fails |
| P4I integrated lifecycle | LOCALLY TESTED, PARTIALLY VERIFIED | [P4I](P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md) historical 438 tests / 54 synthetic assertions, conditional local alpha scope, not product assurance |
| P5B Click | LOCALLY TESTED, PARTIALLY VERIFIED | [closure](P5B_CLOSURE.md): historical v1 22/23; owner-corrected v2 23/23; 49 formatting, default 2,629 passed/25 skipped/1 xfailed/31,000 deselected. Memory call count 3; actual retrieval/influence NOT MEASURED |
| P5C comparison, corpus and instrumentation | PROPOSED; NOT IMPLEMENTED as an integrated experiment; BLOCKED | [proposal](P5C_EXPERIMENT_DESIGN.md); no arm outcomes, finalized task set, independent oracle bundle, measured coverage or approved experiment budget |

## Actual component boundaries and reuse assessment

| Boundary and code | Observed behavior, tests and dependencies | Suitability / remediation |
| --- | --- | --- |
| Identity/ingestion: `store.py` `Store.create_project`, `create_episode`, `append_events`; `_database.py` `transaction`; adapter `Adapter.__init__`, `write` | Project/episode scope, SQLite transactions, event idempotency and content hashes; adapter derives `codex:` + SHA-256 of absolute root, writes source event then record. `tests/test_foundation.py`, `test_transactions.py`, `test_codex_adapter.py` cover boundaries and interruption | Reuse local SQLite/FTS5 where isolated; path-derived project IDs change on copies. Event-first adapter operation spans steps, not one end-to-end assertion transaction; no inference that caller text is true |
| Structured records/history: `records.py` `put_records`, `get_record`; `inspection.py` `inventory`, `inspect`; adapter `provenance` | Explicit event/source links, active/provisional/superseded state and explicit replacement; `tests/test_records.py`, `test_codex_inspection.py`, `test_codex_freshness.py`. Inventory filters after bounded scan; pages do not share a snapshot | Reuse explicit lineage and exact-ID inspection; source labels are caller assertions, not authenticated provenance. No semantic supersession, fact checking or complete inventory claim |
| Retrieval: `records.py` `_literal_query`, `_retrieve_snapshot`; `context.py` `assemble_context` | Alphanumeric literal terms ANDed, project/state/fingerprint filter then SQLite FTS5 BM25 plus binary ID tie break; capped candidates, exact-byte packing in one snapshot. `tests/test_retrieval.py`, `test_context.py` | Reuse as *existing* treatment, not a semantic retriever. Vocabulary, inflection, missing ID/source-label indexing, cap/truncation and null fingerprints can miss/reintroduce stale claims; evaluate observed misses |
| Freshness/continuation: `verification_scope`; `checkpoints.py` `checkpoint`, `resume`; `compatibility.py` `tracked_state` | Truth/freshness reported unverified; generation/boundary/fingerprint checks, explicit legacy classification and tracked Git state. `tests/test_checkpoints.py`, `test_codex_checkpoint_compatibility.py`, `test_codex_legacy.py` | Reuse only if separately authorized; checkpoint is not filesystem restoration, untracked/ignored files are excluded, legacy/non-Git limits apply. Session identity cannot be inferred from checkpoint alone |
| MCP transport: `episodic_memory_codex/__main__.py` `serve`; `__init__.py` `Adapter.call`, `TOOLS`; `scripts/codex_memory.py` | Seven explicit tools with bounded JSON messages and typed errors; read/write action validation, query and response bounds. `tests/test_codex_adapter.py`, `test_codex_request_ids.py`. Launcher uses `ProjectLease` lifetime; direct module has weaker idle lease | Useful local interface; no authentication, isolated arm context, automatic observation or security proof. `reviewed=true` is caller assertion. Concurrent/no-follow protections are scoped; source must be reviewed |
| Locks/failures: `_database.py`, `coordination.py`, `checkpoints.py` | SQLite transactions/busy handling, schema checks, cooperative directory leases, connection confinement; crash/rollback/busy cases in `test_transactions.py`, `test_checkpoints.py`, `test_codex_reset.py` | Reuse in tested local POSIX scope; non-cooperating processes, shared hosts, power loss and network mounts remain unverified |
| Guard/supervisor: `tools/memory_call_guard.py` `SharedBudget`, `serve`; ignored `.local/p5b-20261205/run_authorized_session.py` | Guard uses `flock` shared counter and four-name read-only allowlist; `tests/test_memory_call_guard.py` checks limit, invalid input and subprocess. Historical supervisor had one guarded process group, timer and three counted calls | PARTIAL only: direct shell/DB/other MCP, prompt/tool inventories and counter manipulation may bypass. No complete attempt ledger, session-wide non-bypass proof or hard remote spend/cancellation bound. Requires review and separate validation; not a P5C controller |
| Trace: `src/episodic_trace/__init__.py` `validate`, `import_batch`, `verify` | Opt-in reviewed/redacted import of bounded JSON, task/session IDs, ordering, file locators, hashes and optional metrics; append-only SQLite triggers. `tests/test_trace.py` | Reuse schema/import concepts only; no automatic agent interception, true provenance authentication, completeness or cache-token field. Must not claim it records live events |
| Oracles/harness: `scripts/p4c_oracle_v2.py`, `src/episodic_bench`, `src/episodic_coding`, P5B local oracles | Separate synthetic evidence scoring, standalone request-ID oracle and v1/v2 Click tests exist; `tests/test_p4c_oracle_v2.py`, `test_benchmark*.py`, `test_coding.py` | Reuse methodologies only after independent task-specific validation. P5B v1 contradiction demonstrates why a frozen oracle still needs independent review; no complete P5C task oracle exists |

Python 3.14.5, SQLite 3.53.4 and an in-memory FTS5 table were verified locally;
the runtime's declared Python 3.12+ support is not a full tested matrix. Tests
are evidence for their fixtures, not independent external verification. Full
offline suite in this assessment: **453 tests, OK**, 29.903 s test time /
30.043 s wall; `tests/run_offline.py` denies/counts Python socket audit events
in its parent process. It is not a whole-process-tree firewall. No suite was
run against a persistent research-memory database.

## Methodology and corpus

In [P5C proposal](P5C_EXPERIMENT_DESIGN.md), A has repository, Git, docs,
contemporaneous notebook and legitimate reacquisition; B has the same plus
memory. An added interface changes tool schema/prompt/cache and formation cost;
randomized paired assignment and matched inputs help estimate an **overall
assigned access effect on the selected tasks**, if all preconditions hold.
They do not isolate representation from attention, ordering, provider drift,
memory curation, unequal tool exposure, human intervention or intrinsic model
variance. Information only given to B instead estimates an information-access
bundle, not retrieval efficiency. A notebook/search/reacquisition must be
allowed to win. Cache is a measured/unknown confound, not a token-cost shortcut.

Presence, recovery, display, source consultation, decision adherence and
implementation correctness are separate variables. A returned record does not
show it was read or caused an action. An earlier repeated error requires a
recorded earlier failure and a later observable matching action, not inferred
forgetting. Runtime integration failures are not automatically model reasoning
failures. Per-arm/instance outcomes, absence/missingness and all attempted
costs must remain visible.

Eligibility requires authentic earlier source/order, a genuinely later task,
demonstrable dependency, a non-trivial wrong outcome and independent executable
oracle, with authorized evidence and ordinary-source visibility map. Current
leads are **not a qualified independent corpus**:

- P3B-FINAL is an actual two-process, source-documented candidate with
  retrieval/resume and a later code repair; the report and tests give a
  plausible oracle, but the relevant facts were also in ordinary sources and
  independent dependency/counterfactual review is absent. The already completed
  repair is not an unresolved fresh task. Original approved raw receipts are
  local/private; no broader transcript access is inferred.
- P4A is an authentic paired *documentation* task. Both arms succeeded and
  ordinary sources sufficed; one task, unequal cache and incomplete cost do not
  show a necessary historical dependency.
- P5B Click is a genuine upstream issue with local patch and oracle, but its
  compatibility requirement is public documentation/tests and the session did
  not retain individual memory outputs/decision ordering. It is a candidate
  for recoverability/effort study, not a demonstrated unique memory dependency.
- E1–E4 in [P2E-1](P2E_1_REAL_EPISODES.md) document incidents/continuity or
  report-only leads; missing original interactions, unproven causal forgetting
  and available source prevent declaring them qualified memory-dependent tasks.
  P2D-O/W and P2E-0 task stories are synthetic instrumentation/benchmarks, not
  additional real episodes. No synthetic task was created in this phase.

Prospective corpus acquisition and independent source review are blockers.
The provisional 12-family/three-project target has not been met or independently
verified. More families from the same project/revision or variants of one task
do not become independent merely by relabelling them.

## Oracle and outcome corrections

Existing executable tests, `tests/test_records.py` negation/supersession cases,
P4C v2 type/mutation checks and P5B frozen hashes are reusable techniques, not
an independent P5C oracle. For each authentic task, independently review frozen
initial source, provenance, constraints and oracle; include numeric/negation,
obsolete-state, scope, tamper and plausible-mutation checks. P5B width-60 v1
shows both a reproducible failure and a flawed expectation; preserve both v1 and
owner-corrected v2. The participating agent must not write controller tests or
execute untrusted submissions outside a proven isolated runner.

Prospective endpoints should correct the proposal's ambiguity about invalid
attempts. Freeze definitions before execution:

1. **End-to-end operational success:** successful valid completions / **all
   assigned attempts**. Infrastructure failures/timeouts/aborts count against
   this operational denominator, with separate reason labels; do not attribute
   them to reasoning defects. Missing final outcome is not silently success.
2. **Task success conditional on valid execution:** independent oracle and all
   assessed mandatory constraints pass / attempts meeting predeclared validity.
   Report invalids and the all-attempt denominator beside it. This conditional
   outcome can be selection-biased when validity differs by arm.
3. **Infrastructure validity:** valid attempts / all assigned attempts, with
   failures by environment, observation, isolation, model/scaffold and policy.

Timeouts and aborted attempts retain the actual outcome and assigned
denominator. Unassessed constraints and missing telemetry are unknown; missing
required evidence makes a run invalid rather than a pass. Zero denominators are
undefined. No retries by default; any pre-registered retry policy must include
original attempts and costs, enforce equal treatment, and never replace a failed
outcome. Freeze acceptance, data inclusion, expected mutation responses and
scoring before outcomes. [Instrumentation matrix](P5C_INSTRUMENTATION_GAP_MATRIX.md)
describes what remains unobservable.

## Statistical calculations: hypothetical, not a power claim

Exact deterministic enumeration of a two-sided conditional McNemar/binomial
test with n=12 **independent paired families**, alpha=.05, q=P(discordant),
delta=P(B-only success)-P(A-only success). Let p+=(q+delta)/2 and
p-=(q-delta)/2; sum the multinomial probability of outcomes whose exact
conditional two-sided binomial p-value <=.05. No model outcomes or observed
discordance estimates were used. Within-family variants are not independent;
if correlated or repeated, this n=12 calculation is optimistic/inapplicable.

| Hypothetical q | delta | Exact rejection probability |
| ---: | ---: | ---: |
| .4 | 0 | .0080 (conservative type-I rate) |
| .4 | .1 | .0172 |
| .4 | .2 | .0536 |
| .4 | .4 | .3348 |
| .8 | 0 | .0227 (conservative type-I rate) |
| .8 | .2 | .0639 |
| .8 | .4 | .2308 |
| .8 | .8 | .9961 |

At q=.4 even the maximal delta=.4 yields only .335 power. At q=.8,
approximately **delta=.6888** is required for 80% power under these strong
assumptions; at q=.6, about .5884. Six all-one-direction discordant pairs are
the minimum to reach a two-sided exact p<=.05 (p=.03125). Illustrative 95%
Wilson interval for 6/12 in a *single* arm is [0.254, 0.746], not a paired
effect interval; exact Clopper–Pearson lower bound for 12/12 is .735. These
describe imprecision, not definitive P5C MDEs. Pilot data on discordance,
family dependence, validity/missingness and a meaningful effect are needed;
no such agent pilot is authorized here. Multiplicity for secondary endpoints,
task-order/cache confounding and uncertain family independence limit inference.

## Resources, cost and reproducibility

Twelve paired families require **24 continuation sessions** as a deterministic
minimum, before common preparation, independent review, any permitted replication
or failed/invalid attempts. If one preparation session per family is required,
that illustrative total is **36**, not a measured operational requirement.
One additional replicate on k families adds 2k continuation sessions. Minimum
success floor, power-based n and retries are not frozen; do not auto-replace
invalid runs. Human curation/oracle/instrumentation/security-review hours,
storage, local compute and independent-review effort are **UNKNOWN**.

P5B's single session reportedly used 420,379 input tokens of which 394,496 were
cached and 4,492 output tokens, 116.165 seconds; one task/client is not a
representative per-task expectation and cannot be extrapolated as cost. Provider
billing, cache prices, retries, human time and memory formation cost are
**NOT_MEASURED**. No rate basis, live provider identity or hard admission is
established. Zero authorized additional monetary expenditure is not evidence of
free inference; if essential model/API usage would incur extra charges or cannot
meet the approved resource policy, execution is blocked pending owner decision.

[P5B inventory](P5B_CLOSURE.md) locates/hash-classifies the pinned public Click
baseline, local uncommitted patch, v1/v2 oracles and ignored logs. A reproducible
sanitized package would need approved copies of those plus environment/versions,
frozen P5C tasks/source availability, oracle/score code, assignment seed,
instrumentation schema, permitted configuration and sanitized result receipts.
Some are untracked or ignored locally and require explicit access/review; live
client outputs/decision ordering were not retained and cannot be reconstructed.
Original private database, credentials and conversations stay excluded. No
package was created or transferred. Source hashes identify bytes, not complete
provenance or independent authenticity.

The [readiness checklist](P5C_READINESS_CHECKLIST.md), [gap matrix](P5C_INSTRUMENTATION_GAP_MATRIX.md),
[roadmap](P5C_IMPLEMENTATION_ROADMAP.md) and [execution receipt](P5C_FEASIBILITY_EXECUTION_RECEIPT.md)
give concrete remaining work. No follow-on stage is authorized by this audit.
