# P5C — proposed cross-session memory experiment

2026-12-08, Australia/Perth. **PROPOSAL ONLY: NOT REGISTERED, NOT READY TO
DISPATCH.** This design does not reopen the closed P4C experiment or treat its
controls as proven. P5B shows one local implementation and v2 test pass; its
memory retrieval and influence were not retained. No authentic independent
task corpus, observer, validated instrumentation, prices, provider, spending
cap or permitted execution environment is established here. All prospective
quantities remain proposed until feasibility review and owner authorization.

## Research questions and hypotheses

Primary question: under the same practical engineering conditions, does access
to persistent episodic memory change the probability that a fresh-session
agent completes an independently verified task while preserving applicable
historical constraints? Secondary question: does it change total cost per
successful task after formation, maintenance, retrieval and failure costs?

| Claim under test         | Falsifiable alternative                                                                                  | Null / reference                                                                           |
| ------------------------ | -------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| H1: task success         | Memory-enabled success probability differs on eligible tasks                                             | Paired success probabilities are equal; state this as a null, not proof of equivalence     |
| H2: constraint adherence | Memory-enabled work has a different rate of preserving all applicable current constraints                | Same paired rate; separately count contradictions, negation/numeric and stale-state errors |
| H3: retrieval            | Memory availability changes whether a required historical item is recovered before the relevant decision | Same paired rate; available does not mean read or relied on                                |
| H4: economic cost        | Total cost per successful task differs after all costs are counted                                       | No difference; not evaluable if required cost or success denominator is missing            |
| H5: repeated error       | Memory-enabled work changes the incidence of repeating a documented earlier failed action                | Same paired incidence; only independently documented past failures are eligible            |

These are two-sided, non-directional proposals; no superiority is presumed.
Pre-register any directional claim or minimum worthwhile effect before outcomes.
A source/notebook baseline may be as good or better.

## Task eligibility and information access

Select real, authorized, independently sourced multi-session coding episodes;
do not claim such a corpus already exists. A task is eligible only when an
independent reviewer can link (1) an authentic earlier requirement/decision
and its timestamp/order, (2) a later independently useful coding task, and
(3) a concrete outcome that a trusted oracle can distinguish if the requirement
is violated. Record revisions, negations, supersession, provenance and actual
visibility at the later session. A task's historical dependency must be
demonstrated by evidence and counterfactual test design, not assumed because a
memory record exists. Explicitly label readily recoverable, costly-to-find,
session-only, obsolete and necessity-unproven information.

Normal repository source, tests, documentation, full authorized Git history,
ordinary tools and a contemporaneous notebook remain available to both arms.
Do not hide repository evidence, fabricate unavailable facts, or suppress
legitimate source reacquisition to favor memory. If essential information is
unavailable to the control and provided only to treatment, the contrast is an
**information-access comparison**, not a clean estimate of representation or
retrieval efficiency; report it separately. A strict matched-information
comparison gives both arms the same contemporaneous source export/notebook,
and tests the representation/access path, not exclusive preservation. If the
source cannot be legitimately shared under both conditions, do not include
that case in the matched primary analysis. Honest unrecoverable cases must
reward appropriate uncertainty/reacquisition rather than guessed values.

Construct a source-grounded, contemporaneous notebook and, if applicable,
memory entries **before continuation** from the same legitimately available
facts. No oracle answers, future outcomes, hindsight priorities or privileged
annotations in either. Charge initial creation and subsequent updates; record
missing formation histories as unknown. Record revisions by actual time and
preserve superseded material with labels. Each arm may search any permitted
ordinary source; no forced memory call or source reacquisition.

## Conditions and assignment

| Condition           | Access and responsibility                                                                                                                                                |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| A — memory disabled | Repository, full authorized Git/docs/tests, common contemporaneous notebook and legitimate source reacquisition; no episodic-memory tool, store or preloaded memory text |
| B — memory enabled  | The same resources and notebook, plus the existing project-scoped episodic-memory runtime, with the same approved factual content and ordinary provenance review         |

Create independent clean copies at identical starting commits, with identical
untracked/ignored visibility rules, task specification, oracle, environment,
tool permissions other than the declared memory treatment, resource budgets,
requested model/provider, reasoning settings and client/scaffold version.
Run one fresh session per arm per task instance; actual process/session IDs,
reported model and effective configuration must be recorded. A requested
setting is not proof of a resolved backend revision. Block on mismatches in
observable settings; hidden provider revisions and cache routing remain
unverified and limit attribution.

Randomize arm order within independent task family using a prospectively
registered seed, balance orders and record intervening elapsed time and
cache state. Do not share outputs, prompts, hidden reasoning, generated files,
agent histories, receipts or mutated state between arms. Each arm gets an
identical independently instantiated source copy; memory storage is isolated
from the control and the original project database. Count preparation once
for actual campaign spending and allocate it consistently to each applicable
standalone-arm estimate. A guard on shell writes alone does not isolate MCP,
connectors, browser, file tools, client logs or network services.

## Independent success oracle and frozen scoring proposal

Before exposure to outcome data, independently review and hash each task's
initial tree, source-availability map, applicable current and superseded
constraints, executable tests, mutation controls, scoring implementation,
inputs, assignment and resource limits. The independent reviewer must not use
an untrusted LLM as the sole judge. Keep behavioral tests/oracle under
controller ownership and outside agent write scope; agent-visible task
requirements must be sufficient for a competent solution. Validate the oracle
against plausible incorrect patches, missing negations, numeric violations,
obsolete choices, and malicious or accidental test tampering. Document
oracle blind spots. A controller must not execute arbitrary untrusted output
outside an appropriately isolated, separately authorized environment.

Proposed per-attempt primary score: **1** only if predeclared trusted tests pass,
all applicable mandatory constraints pass their independent checks, the final
patch stays in permitted scope and no safety/validity stop invalidates the run;
otherwise **0**, with a separate reason. An invalid/infrastructure-stopped
attempt is recorded, not silently relabeled as an agent failure or deleted;
report validity and attempted denominators alongside task success. Unassessed
constraint checks are **unknown**, not pass. Lock rules for timeouts, missing
artifacts, invalid attempts and retries before dispatch; no replacements or
post-hoc exclusions without a dated protocol amendment and explicit reporting.

Secondary scores: required-item recovery before decision = recovered/applicable
known items; decision adherence = correct/independently assessed applicable
decisions; repeated errors = repeated documented error instances/opportunities.
Report assessed/eligible coverage and unknowns. Record stale and superseded
assertions shown, actually relied upon, and corrected separately; never equate
retrieval with reliance or truth. For empty denominators report undefined, not
zero or 100%. Report task correctness separately from retrieval measures.

## Privacy-preserving instrumentation — proposed, not implemented

Use a versioned local event ledger or approved existing trace format recording
only observed event ID, arm/task/session ID, monotonic order/time where
available, operation type, approved source locator or opaque record ID,
success/error, returned IDs/count, revision and measured duration/bytes where
available. Do not store raw prompts, source bodies, personal conversations,
credentials, hidden chain-of-thought or unrelated tool results by default.
Record query content only with explicit field-specific consent; otherwise an
opaque query ID cannot independently prove semantic intent. Separate original
events from later reviewer annotations, preserve corrections and approved
redaction history, and record loss/coverage. Hashes detect changes to retained
bytes; they do not prove truth, identity or completeness.

Before any experiment, implement or adapt and separately test the smallest
instrumentation needed to observe _all relevant tool paths_, including MCP,
direct shell/database paths, failures, restarts and guard bypass. The current
guard counts through cooperating processes but does not establish this coverage.
Measure what was actually consulted or returned and when. Independent reviewers
compare only approved observable events and patches against the source-grounded
constraint map; where action-level intent, tool content or source consultation
is not observable, label it **unknown** rather than inferring hidden reasoning.
Blind reviewers to arm identity where practical, report when blinding breaks,
resolve disagreements by a predeclared procedure and preserve both assessments.

Approved receipt location, permissions, owner, access, retention, disposition,
backups/client transcripts and any independent-review sharing require explicit
owner approval before capture. No automatic scraping or publication. Synthetic
fixtures may test instrumentation but are not presented as real-world episodes.

## Cost, budgets and statistics

For each arm count evidence/search operations, memory formation and updates,
database reads/writes, source reacquisition, tool and test calls, incorrect
actions, retries and local elapsed time. Record model input/output/cached token
usage only where provider counters expose it, with attribution/coverage; do not
convert bytes into tokens. Include platform/provider pricing, cache treatment,
subscription opportunity cost where defensible, human effort and any paid
usage in total economic cost. Keep overlapping elapsed intervals separate and
avoid double-counting. If relevant usage, rates or formation effort are unknown,
mark cost **NOT_MEASURED** and do not claim a total-cost comparison.

Proposed estimand: sum of fully measured per-attempt costs divided by number of
independently successful tasks, separately per arm, including failed and invalid
attempt costs in the numerator under the preregistered accounting rule. Zero
successes makes cost per success undefined; partial cost coverage prevents a
full total-cost estimate. Also report per-attempt distributions and exclusions.

Recruit genuinely independent task families from multiple authorized projects;
do not count variants or retries from one family as independent samples.
Provisional feasibility target: at least **12 independent families across at
least three projects**, each paired across A/B, with at least one additional
replication on a separately registered subset if resources permit. This is a
planning floor, not a power calculation or evidence that such cases exist.
Before registration, calculate detectable effects/power under defensible
assumptions, set a minimum acceptable success floor and worthwhile effect,
choose the actual family count and replication strategy, and publish the
feasibility result locally. If sample access, power or source independence is
inadequate, label results descriptive or stop rather than inventing cases.

Pre-specify descriptive per-arm counts and paired family-level differences;
if justified by the final sample, use paired cluster-level confidence intervals
or an exact paired test, preserving family grouping and repeat structure.
Register seeds and handling of ties, clustered variants, uncertainty and missing
data. Predeclare one primary endpoint; label all others exploratory and avoid
post-hoc winner selection or strong generalization from small samples.

Actual provider, requested model, data exposure, prices/rate basis, currency
cap, token/call/retry limits, local time, per-task budget, and total attempted
sessions are **PENDING OWNER / NOT MEASURED**. Before dispatch, owner must
authorize explicit numbers, funding source, exposure and stopping behavior;
demonstrate worst-case admission/reservation and usage reconciliation, or obtain
an explicit prospective exception with understood residual risk. The earlier
one-session subscription exception does not automatically authorize P5C. A
timer, local kill or subscription is not a hard remote monetary cap.

## Mandatory pre-execution gates and stopping rules

1. Owner approves projects, authorized source/session exports, consent, data
   fields, retention, task set, exact baseline/treatment and resource limits.
2. Independent task/source and oracle review establishes eligible historical
   dependencies and executable mutation-sensitive success checks. Register
   hashes, assignments, analysis and stopping rules **before outcome runs**.
3. Verify effective isolation across shell, file reads/patches, MCP subprocesses,
   connectors, browser, network and client/runtime state using harmless canaries;
   verify both privacy and arm separation. Unknown paths block execution.
4. Test formation/retrieval/decision/cost instrumentation, concurrency,
   restarts, event coverage, tampering and redaction with synthetic nonsecret
   fixtures. Establish an independent scoring and receipt-hash verification path.
5. Verify provider/scaffold configuration, authorization, budget admission and
   local stop/reconciliation mechanisms without claiming remote cancellation.
6. Stop immediately for privacy breach, unexpected access, unapproved paid
   work, budget exhaustion, changed frozen artifacts, unsafe execution,
   irreconcilable model/config mismatch, missing required telemetry, corrupt
   evidence or owner withdrawal. Preserve approved sanitized evidence; no
   unregistered retries, fallback model or silent criterion changes.

**Readiness: BLOCKED.** Authentic eligible cases, independent review, effective
multi-surface isolation, instrumentation and explicit budgets/authorization
remain outstanding. This document is a proposal; it does not implement or
execute P5C or establish any measured performance improvement.
