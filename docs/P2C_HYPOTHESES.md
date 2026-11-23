# P2C competing hypotheses and ranking

Status: proposals only, 2026-11-22. No selector, feature extractor or model was implemented. Broad novelty confidence is low given the [prior-art register](P2C_PRIOR_ART.md), especially task utility, coding lifecycle and failure-feedback research. The [P2D proposal](P2C_P2D_PROTOCOL_PROPOSAL.md) defines common outcomes and future gates. Earlier H1–H8 remain historical motivations, not established results.

## Shared estimand and information boundary

The primary future economic objective remains total operating cost / successful task trajectories, including failures and formation costs, subject to success floor and noninferiority. A secondary diagnostic is the paired change in executable success when a selected memory is removed under controlled context. Omission harm is a counterfactual property of a task, reader, memory set and budget—not an intrinsic scalar fact about a record. Interacting constraints can have joint value even when individual ablations show none.

Selection may use only prior episodes available by the cutoff, explicit caller metadata, current task/allowed repository files, public test feedback already earned by the same arm, and costs measured on prior train/dev work. Hidden oracle tests, future episodes, case-family names, oracle-required IDs and post-outcome labels are forbidden inputs. Historical outcomes may train a predictor only on disjoint train families; annotation and feature-construction costs must be charged. All baselines receive the same raw evidence and permitted metadata. If an arm acquires extra evidence, its calls/time/tokens count and competitors receive the same acquisition permission.

## H0 — A simple scoped notebook is sufficient

**Mechanism:** retain explicit active requirement/decision records in a bounded notebook; deterministic task-scope filtering; exact text first, existing lexical fill afterward. No inferred importance, summarization or learned model. Exceeding the agreed mandatory notebook budget fails explicitly. This is a deliberately simple alternative, not a new-algorithm claim.

**Distinction:** none claimed from structured state, caller pins or established note systems. The experiment asks whether additional complexity is unnecessary in the narrowed setting.

**Available information:** caller-authored categories and file/module scope known when recorded, explicit supersession, current task and remaining byte budget. These labels must not encode hidden “required” IDs; evaluate missing/noisy labels separately.

**Defeating baseline:** no-memory plus ordinary repository/source search; a strong hybrid retrieval arm, or H1 if it improves cost-constrained success reliably. Compare to a pinned list without task filtering to isolate value of scope.

**Outcome/prediction:** H0 meets the shared success/noninferiority gates and is at least as economical as complex selection. **Failure:** many requirements compete for budget, metadata is absent/misleading, or critical facts have untyped sources. **Overhead expectation:** indexed metadata reads and bounded sorting/serialization; no model calls; cost grows with candidate count and must be measured rather than asserted negligible.

**Falsification:** on new family-held-out tasks, a registered complex comparator passes feasibility and achieves an upper confidence bound on cost ratio below 0.90 relative to H0, or H0 fails noninferiority while another arm passes. Failure to detect a difference is inconclusive, not proof of sufficiency.

## H1 — Observable omission-risk signals add value beyond the notebook

**Mechanism:** estimate task-conditional failure risk from cheap visible signals such as affected-file overlap, unresolved obligations, explicit prohibition, age since an explicit revision and prior earned test failures. Prioritize exact evidence according to expected avoidable failure/rework per exposure cost, allowing bundles of interacting requirements. This is a mechanism sketch, not implemented scoring code.

**Distinctive restriction to test:** no oracle utility labels at selection time, no selection-time LLM, local CPU budget, and executable multi-session coding outcomes. Task utility itself is already studied (R10); a numerical importance score or cost-sensitive ranking is not claimed novel. Any contribution would be evidence that these limited signals generalize beyond explicit typed scope and strong retrieval, not merely a different name.

**Available information:** common inputs above; learned calibration, if used, is fit only on past train-family outcomes with fixed feature/schema versions. Future failure severity cannot be supplied as gold metadata. **Defeating baselines:** H0, shuffled-risk scores, simple kind/recency ranking, and an established hybrid/reranker with equal budget. All receive identical annotation information.

**Outcome:** satisfy success floor/noninferiority while reducing cost per success by the registered margin; diagnostic calibration and missed-constraint severity accompany ordinary success. **Failure:** rare events are not predictable, training family correlations collapse, severity tags leak truth, or risk estimates cost more than the avoided work. **Overhead:** one bounded local feature/scoring pass plus sorting; initial training/label acquisition and update costs amortized explicitly. No measured latency is promised.

**Falsification:** a sufficiently precise interval excluding the registered benefit, or demonstrated failure under family shift/signal permutation, defeats the claimed effect in that setting. An advantage only when supplied oracle criticality falsifies deployability. Failure to clear a success or cost confidence-bound gate blocks the benefit claim but can be inconclusive rather than evidence of no effect. Report joint-obligation misses rather than assuming additive item utility.

## H2 — Deferred source reacquisition beats elaborate preselection

**Mechanism:** preserve a small notebook and source references; trigger bounded reread when an allowed public test fails, a required visible field is absent or a repository fingerprint changes. Trigger must be fixed from train/dev; no hidden-oracle probe. Prefer reconstructing current evidence when needed rather than predicting all future value.

**Distinction:** narrow local, non-model trigger and source-reacquisition economics; adaptive recall and failure-triggered exposure have direct precedents (R11/R13/R16), so novelty is low. This is a competing explanation for any benefit attributed to H1.

**Available information:** observable test/lookup status, current repository state, retained references and remaining budget. Source archives must be equally accessible to every arm and bytes read/exposed charged. **Defeating baselines:** always-reread, always-retrieve, H0 and H1; a faithful existing failure-gated memory method if subsequently approved.

**Outcome:** lower full cost per success under the same gates, measured time-to-first-correct-edit and repeated actions. **Failure:** sources disappear, erroneous actions are irreversible, failure feedback arrives too late, or reread cost exceeds selective retention. **Overhead:** extra local lookups/test executions and possible later reader tokens; worst case adds a failed attempt and a full reread. No free recovery allowance.

**Falsification:** no advantage over fixed reread schedules, benefit disappears after charging repeated work, or failure/severity rate exceeds margin. Include irreversible-action simulations and unavailable-source controls so the mechanism can lose.

## H3 — Ordinary repository state dominates episodic memory utility

**Mechanism:** a no-episodic-memory baseline uses current files, standard search and public tests. The competing hypothesis is that much apparent memory value disappears when agents can reconstruct information from legitimate persistent task artifacts.

**Distinction:** no algorithmic novelty; a negative/replication hypothesis. R10's reported coding nulls motivate testing the boundary, not assuming them universal. Distinguish genuinely transient historical requirements from recoverable code/documentation.

**Available information:** current task and ordinary repository state only; no prior conversation or hidden memory archive. Persistent notes deliberately written by a memory arm count as memory and are not leaked into this control. **Defeating baseline:** H0/H1/H2 on audited memory-dependent tasks with equal tool access; no gold full-context privilege.

**Outcome:** memory adds no reliable task success or economic value on recoverable/irrelevant strata, with a preregistered interaction by information availability. **Failure:** requirements are genuinely absent from current files, or reconstructing them consumes greater cost. **Overhead:** repeated search/tests, no memory formation. Charge all actions, not just memory API calls.

**Falsification:** a memory arm clears joint feasibility/economic gates on realistic recoverable tasks after leak auditing and equal access. A zero-memory floor engineered by hidden random answers is insufficient to refute the hypothesis for ordinary coding work.

## Ranked research priorities

Ranks are qualitative judgments before new data, not measured scores or novelty certification. “Validation cost” includes task construction and future task execution; no money is authorized.

| Priority | Hypothesis | Novelty confidence | Technical feasibility | Evaluation tractability | Potential benefit | Overfitting risk | Validation cost |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | H3: test whether memory is needed | None as method; useful replication boundary | High offline visibility audit; model effect untested | High for leak/oracle checks, medium for agent causality | High decision value; may avoid unnecessary system work | Medium: contrived hidden facts can force a result | Low offline; model validation separate/unbudgeted |
| 2 | H0: scoped notebook suffices | None claimed | High with caller metadata | High for mechanics, medium for realistic metadata | Potentially high practical simplicity | Medium: manually perfect labels favor notebook | Low local prototype cost; formation labor still charged |
| 3 | H1: cheap omission-risk adds value | Low; narrow gap unverified | Medium; calibration/data difficult | Medium-low, needs enough independent failures | Possibly high if signals generalize | High: rare failures and scope-label leakage | Highest data/validation burden |
| 4 | H2: deferred reacquisition wins | Low; close adaptive-recall overlap | Medium-high if sources persist | Medium; repeated-action costs essential | Possibly useful for changing repositories | Medium: available archives can make tasks trivial | Medium; source/retry instrumentation |

Priorities H3/H0 can defeat the need for H1. Prefer them first rather than treating novel selection as the predetermined outcome. Do not implement any hypothesis under P2C. A P2D offline gate may validate the new task/oracle design; any policy implementation or model experiment requires its own explicit scope approval.
