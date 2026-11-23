# Proposed P2D protocol — memory necessity before new selection

**DESIGN ONLY. Not registered for execution and not authorized by P2C.** Version: proposal-1, 2026-11-22. Decision context: [report](P2C_REPORT.md), [competing hypotheses](P2C_HYPOTHESES.md), [prior-art register](P2C_PRIOR_ART.md). No workload, oracle, new selector or agent framework is implemented here. No paid/model/embedding service is authorized.

## Purpose and separation of stages

First establish that realistic multi-session coding tasks have measurable, non-leaked historical information dependencies and reliable executable outcomes. Then, only under separate authorization, compare simple memory alternatives before more complex policies. The broad objective is not novel; the potential evidence gap is whether cheap, legitimate selection-time information adds value under constrained local operation.

- **P2D-O (proposed offline gate):** design/freeze new repositories and trusted tests, validate positive/negative patch fixtures, provenance, visibility, deterministic replay and accounting using fixed scripted decisions. Zero model calls. Scripted success verifies mechanics only, never LLM utility or inference savings. No adaptive coding-agent framework is required.
- **Later model study (not authorized, not implied by P2D-O):** use an existing pinned agent scaffold and approved model(s), exposure permissions and hard spend limits. This requires a new explicit authorization. Local models also require separate scope approval and have computational cost; “offline” does not silently authorize model inference.
- **Policy development:** H1/H2 or any production change is excluded from P2D-O unless the future user authorization explicitly includes it. P2C creates proposals only. Existing P1/P2A/P2B files, policies and artifacts remain immutable controls.

## New workload families and independence

Proposed inventory: **30 independently authored repository families: 6 train, 6 dev, 18 test**. Each family contains four distinct task arcs, each evaluated at two session horizons (4 and 10 sessions). Thus 240 paired task conditions per arm, including 144 held-out conditions in 18 test-family clusters. An arc's horizons share the same requirement and terminal task; extra sessions vary intervening legitimate work, not merely repeated noise. Repeated reader seeds are nested in arcs and never increase the independent-family count.

These counts are design targets, not a power claim. Before freezing, a disjoint pilot must estimate family variance, oracle yield, budget feasibility and the sample size needed for the selected effect. If 18 clusters are insufficient, either prospectively amend sample size before held-out access or label the study descriptive/inconclusive. Never enlarge a study because a held-out confidence interval narrowly misses a target.

Proposed family briefs below define distinct engineering problems, not existing P2B templates or numerical/identifier renamings. No P2B case, truth label, sentence template, seed, code fixture or outcome may train, calibrate or choose policy parameters. P2B can motivate diagnostic categories only. Author new tasks without copying its early-one-fact/distractor construction. If family briefs share substantive code, oracle templates or causal designs, merge their analysis cluster or redesign before freeze; a nominal repository name does not establish independence.

| Split | Proposed independent repository families | Examples of executable contract checks |
| --- | --- | --- |
| Train (6) | streaming CSV importer; locale message formatter; package version comparator; image-header parser; graph traversal library; batched command dispatcher | incremental parsing, stable formatting, ordering, bounds, traversal invariants, allowed side effects |
| Dev (6) | build dependency planner; calendar recurrence engine; schema-compatible settings loader; archive path normalizer; resource-pool shutdown manager; incremental static-site indexer | dependency ordering, recurrence boundaries, backwards compatibility, traversal denial, cleanup, incremental consistency |
| Test (18) | append-only accounting library; content-addressed backup catalog; incremental parser combinators; plugin compatibility resolver; reversible data migration tool; async cancellation coordinator; binary streaming decoder; edit-range mapper; sparse matrix serializer; filesystem watcher reconciler; document redaction transformer; sandbox path resolver; resumable batch exporter; idempotent job scheduler; immutable collection adapter; transactional configuration reloader; bidirectional schema adapter; package artifact verifier | family-specific arithmetic/state invariants, atomic file updates, parser composition, compatibility, migration round trips, cancellation cleanup, chunk boundaries, span mapping, serialization, coalescing, redaction retention, containment, resume order, duplicate avoidance, immutability, rollback, schema round trips, artifact validation |

Use small synthetic Python projects with standard-library dependencies where practical, authored entirely within this repository in a later phase. They model realistic change sequences; they are not claimed representative of industrial repositories. Public issue datasets are a future replication option only after provenance/license/contamination review and authorization; do not fetch or edit other local repositories now.

Each family's four arcs are assigned before policy trials to: (1) an unrecorded-in-current-files but previously communicated requirement; (2) an explicit authorized revision replacing an earlier requirement; (3) a self-contained/recoverable task with irrelevant historical memory; (4) an insufficient-information task with a legitimate request-for-clarification outcome. Vary obligation location across early/middle/recent sessions and the number of jointly necessary constraints. Balance stale and valid hints, low/high lexical overlap, repository drift and distractor usefulness independently of the chosen policy. Avoid making all recent information irrelevant.

An arc records issue requests, permitted source observations, public test outputs, edits, repository snapshots and session cutoffs. Every arm begins from the same snapshot and receives identical external information schedules. At each restart all private process state is cleared except the arm's declared memory. The code working tree persists equally across arms; memory-specific notes/archives are isolated. Current code can legitimately reveal earlier facts. Measure this instead of deleting inconvenient evidence to force memory superiority.

## Visibility, leakage and contamination controls

For each terminal task, enumerate allowed information at selection time: current issue, current repository, available public tests, permitted prior source archive, explicit caller metadata and earned tool results. Hidden tests, gold patches, outcome labels, future sessions and oracle-required IDs live outside agent-readable/writable paths. Search names, filenames, fixture IDs, error strings and persistent artifacts for answer leakage; no answer-bearing identifiers like `required-record-7`. Rename equivalent nonsemantic identifiers to test leakage sensitivity.

Maintain two explicit source-access strata: **recoverable**, where every arm can reread the same ordinary repository/archive and pays the same read/exposure costs; **history-only**, where the earlier conversation was observed by all arms but is unavailable after restart unless the arm retained it. Do not deny only the no-memory arm a source available to other arms by default. A deliberate retained transcript is a memory policy and counts toward storage and read budgets.

Use a blinded author/reviewer split for new held-out families, if staffing permits. If the same developer can see all cases, label contamination resistance limited and avoid claiming secret held-out data. Cluster shared generators, code ancestry and problem templates into one split. Hash repository bases, trusted tests, visible schedules, memory annotations, protocol, policies and analysis scripts before held-out execution. Keep an append-only attempt manifest. Freeze historical P2B artifacts separately and forbid importing them into tuning files. No source rewriting after observing held-out scores.

## Executable success and oracle validation

Primary task success is binary: all required family-specific regression and constraint tests pass in a fresh evaluator, permitted-edit and side-effect invariants hold, and the trajectory terminates within its total budget. Constraints may include negative behavior, exact numeric boundaries, no mutation of protected data, temporal replacement and preservation of unrelated behavior. Do not use an LLM judge as the primary oracle.

Trusted tests are outside the agent's writable tree; validate exit codes, expected test collection counts and explicit verdicts. A missing verdict/import failure is an infrastructure-invalid evaluation, not silently “success” or “policy failure.” If the agent caused the import/collection break, it is task failure. Record cause with immutable evidence. One deterministic rerun is permitted only for a documented infrastructure failure; retain both attempts/costs. A second infrastructure failure makes that pair unscorable; report excluded counts and worst-case bounds, and do not certify the primary gate if exclusions exceed the preregistered 2% threshold. Budget exhaustion, invalid patches and agent-caused exceptions are failures with full costs.

For every arc validate a known-good patch, the unchanged starting state, a near-correct patch violating each mandatory invariant, and a malicious patch that edits/disables tests. Required bad variants must fail. Check inherited world state: task completion must reflect the authorized final change, not an already-satisfied predicate from an earlier session. A clarification task succeeds only through a fixed machine-checkable request identifying the missing field and no prohibited speculative edit; report it separately from code-change success. Partial test passes are diagnostic only.

P2D-O scripted fixtures select from fixed visible-input-derived actions and patches solely to validate orchestration/oracles; they are not an adaptive agent and cannot establish model capability. The oracle must not generate policy inputs or train on held-out outcomes.

## Baselines and applicability

Names below are **new-study labels**, not redefinitions of frozen B0–B3.

| Arm | Proposed control | Fairness requirement |
| --- | --- | --- |
| N | No episodic memory; normal files/search/public tests | Same tools and persistent code state; no hidden prior transcript. |
| F | Full retained history under the real shared cap | Predeclared overflow behavior, no unlimited-context advantage. Large-cap diagnostic separate and fully costed. |
| R | Recent exact history under the same cap | Fixed whole-event packing; no gold pin injection. |
| L | Ordinary lexical retrieval with current-state filtering | Candidate/byte limits frozen on dev; explicit accounting for broader search. |
| S | H0 scoped typed notebook plus lexical fill | Same caller labels available to all arms; no oracle criticality. Missing/noisy label strata. |
| Q | Fixed periodic source reread | Same source availability as N/S; charge reconstruction/tool actions. |
| H / X | Established hybrid retrieval / reranking | Later only if dependencies, model availability, local resource constraints and implementation authorization are satisfied. Unrun arms are NOT EVALUATED, not defeated. |
| C | Existing rolling compaction policy | Later model authorization, pinned writer/prompts/triggers; charge formation and failed compaction. No free precomputed summaries. |

Proposed initial scientific comparison for a later approved model study: S versus N on memory-dependent and recoverable strata, then S versus the strongest dev-qualified established memory baseline. Choose the latter by a preregistered dev-only rule: meet the success floor, then lowest full cost; ties use higher success then fixed arm ID. Freeze selection before any test outcome. H1/H2 are optional subsequent challengers, never assumed winners.

All arms handle legitimate visible mandatory requirements under a separately registered shared contract. Do not copy P2B's pinned-case applicability asymmetry into an “overall winner” score. If an arm cannot meet a contract, report inapplicability and common-case comparisons separately and do not claim it dominates the full target distribution. Oracle full-evidence and matched-budget random-memory arms are diagnostic upper/control conditions only, never deployable competitors. Add shuffled irrelevant memory, deliberately stale memory and paired no-memory controls. Test source absence without requiring fabricated recovery.

## Resource parity, context ordering and accounting

Proposed offline ceilings per task condition: 64 KiB memory exposure per decision, 200 candidates inspected, 100 MiB retained memory, 120 local actions, 10 minutes wall time, 60 CPU seconds for memory operations. These are new-study proposal ceilings, not changes to the runtime's 50-result contract: a wider retrieval experiment would require separate implementation approval and a new version. P2D-O initially uses the existing API's cap 50 and records this restriction; it does not silently implement 200-result retrieval. Freeze exact ceilings after the independent feasibility pilot and approval, before test access.

Later model study proposal: one pinned reader/agent configuration, 16,384 input tokens per decision including system, task, repository and memory; at most 4,096 of those for memory; 2,048 output tokens per call; 24 reader calls and 120 total tool actions per trajectory. Enforce cumulative 393,216 input and 49,152 output token ceilings, plus a separately approved currency/time ceiling. These are ceilings, not a promise that the chosen model supports or uses them. Writer/selector calls cannot evade the global spend/time reservation; any extra model operations and local compute must be metered. No provider, model, price or currency cap has been approved, so model dispatch remains forbidden.

Byte and token caps are distinct. Use the chosen reader's verified tokenizer and actual usage fields for model trials; do not turn P2B bytes into invented tokens. Fix serialization and memory placement across arms where they serve the same contract. Compare native formats separately from a matched-content-length diagnostic; never remove metadata from one baseline without versioning/charging the changed interface. Counterbalance arm order and declared memory positions with shared seeds. Keep initial context and filler identical in paired omission interventions, accounting for whether blank/removal controls change length. Do not silently pad only one arm.

For each operation log stage, source cutoff, arm/task, resource use and outcome. Stages are exclusive to avoid double counting: formation (extraction/annotation/consolidation), persistence writes/indexing, reads/retrieval/reranking, assembly, agent inference, tool/source reconstruction, retries and evaluation. Record:

- formation calls/input/output tokens, local CPU/wall time and human annotation minutes;
- write/read counts, bytes, SQLite/WAL snapshots and peak retained storage where measurable;
- selection/assembly CPU and wall time, output bytes/tokens, candidate and omission counts;
- every model input/output/cached token, retry/call, tool action and repeated edit/test;
- checkpoint/restart/replay work, reread/clarification cost and failure/budget stops;
- evaluation CPU/model cost separately from policy-operating cost; no model judge proposed.

`J = (formation + all operating costs over attempted trajectories) / successful trajectories`. Include failed attempts and setup amortization. Zero successes yields infinite J. Report raw resources and no-amortization totals; any reuse amortization uses preregistered volumes 1, 5 and 20 uses, with observed use counts separately. Missing telemetry blocks exact cost claims. Offline local CPU/bytes are resource measures, not dollars or inference economics. Later monetary accounting uses dated approved rates, explicit local-cost scenarios and annotation labor assumptions; credits have economic cost.

Measure local cold-process versus warm repeats separately; OS page cache may remain uncontrolled. Future provider caching requires observed hit/usage counters and comparable prefix identities/order. Unknown cache status stays unknown, not inferred from speed. All model calls reserve pessimistic cost before dispatch; unknown rates or insufficient remaining reserve stop execution. No automatic paid retry is allowed.

## Outcomes, success floor and statistical rules

These numerical rules are **proposed policy choices requiring approval at registration**, not derived from P2B or externally validated universal thresholds:

1. Main outcome: executable trajectory success; separately report code-change and clarification strata, required-constraint violations, successful memory-dependent trajectories, and ordinary recoverable-task success.
2. Feasibility: one-sided 95% lower confidence bound for success >= **0.85** overall, and >= **0.80** on the memory-dependent code-change stratum. If neither reference nor candidate qualifies, no feasible-policy claim is made.
3. Noninferiority: one-sided 95% lower bound of paired candidate-minus-reference success strictly greater than **-0.05**. Sensitive destructive-invariant violations also require no observed violation; this is a gate, not proof of zero population risk.
4. Economic benefit: one-sided 95% upper bound of full cost-per-success ratio below **0.90** against the preregistered reference. All three criteria must pass. A smaller token count or a non-significant success difference alone is insufficient.
5. Secondary evidence diagnostics: required recall macro/micro, exact constraint preservation, stale/current-state mistakes, project leakage, conflict coverage, irrelevant inclusion, source-reference fidelity, truncation/packing/overflow, actual occupancy, abstention, reconstruction frequency and median/p95 latency. Undefined denominators stay null with exact n/d.

Analyze paired arms at the **repository/task-family cluster**, retaining all arcs, horizons and reader seeds together. Equal-weight family means are the primary success estimand; micro task/evidence counts are descriptive. Use paired cluster bootstrap with a fixed 10,000-resample seed for success differences and aggregate J ratios, preserving zero-success/infinite draws. If denominators or cluster count make intervals unstable, report inconclusive; do not drop inconvenient resamples. Bootstrap intervals with few families are approximate. Assess coverage/power in train/dev simulations before freezing, not by inspecting test outcomes. No ordinary independent-case binomial interval over all horizons/seeds.

Choose one primary candidate/reference comparison and joint gate at registration. The joint feasibility/noninferiority/cost claim is an intersection requirement, not an opportunity to pick whichever endpoint wins. Any additional confirmatory candidate comparison uses a preregistered multiplicity correction; family/stratum breakdowns remain descriptive unless separately powered. No optional stopping, best-seed selection or repeated test-set tuning. Release all attempted outcomes in local immutable artifacts; publication is separately authorized.

## Required artifacts and independently testable gates

| Gate | Evidence required before proceeding | Stop condition |
| --- | --- | --- |
| G0 authorization/registration | Explicit P2D-O scope; exact workload inventory, split/cluster definitions, success oracles and resource caps approved. | Missing authorization or requirement to alter frozen P2B contracts. |
| G1 corpus/oracle feasibility | Good/bad/adversarial fixtures produce expected verdicts; no hidden-label/world-state leaks; all splits disjoint by causal/code ancestry. | Invalid oracle, unrealistic dependency, uncontrolled shared templates. |
| G2 offline mechanics | Fixed-script replay across sessions, exact accounting, timeout/error classification, independent rescore, immutable completion hashes; existing 172 tests still pass. | Failed required check; no task-utility claim from scripts. |
| G3 baseline readiness | Pin simple/established baseline definitions and metadata parity; plan unsupported arms honestly; prospective power/cluster audit. | Novelty claim depends on unrun strong controls or oracle-derived features. |
| G4 separate model authorization | Reader/scaffold/provider, exposure, rates and currency/call/token/retry/time limits explicitly approved; calibrated budget controls tested offline first. | Any unspecified rate/cap or new service dependency. P2D-O cannot cross this gate. |
| G5 research decision | New held-out outcomes, all full costs, preregistered joint gate and failure analysis. | No feasible gain: narrow/replicate/stop; do not rescue by weakening baseline or thresholds. |

Artifacts would include new task manifests and base-tree hashes, allowed observation schedules, trusted oracle hashes, mutation fixtures, policy/scaffold pins, environment versions, operation ledgers, complete attempted outputs, split/family summaries, independent rescores and completion manifests. Retain P2B as historical evidence, not tuning data. Nothing in this proposal begins P2D or authorizes model-based experiments.
