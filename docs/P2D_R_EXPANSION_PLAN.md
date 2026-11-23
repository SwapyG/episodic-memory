# P2D-R prospective expansion and success conditions

2026-11-23. Design only. No expanded corpus, agent integration, baseline campaign or model call is authorized by this document. [Fair controls](P2D_R_INFORMATION_FAIRNESS.md), [oracle repairs](P2D_R_ORACLE_AUDIT.md).

## Decision B: repair or expand realism first

Keep P2D-O as frozen engineering fixtures. Build a separately versioned corpus only after explicit approval. A first milestone should establish realistic information dependencies and independently trustworthy oracles, not maximize the number of nominal families. Independent review is a required later gate, but unavailable reviewers must not be represented as completed validation. No external author or reviewer was recruited or obtained in P2D-R; delegation within the same assistant would not constitute independent benchmark review.

Candidate mature-repository domains include a ledger with import/storage/reporting layers, a calendar service with recurrence/timezone adapters, a dependency build planner with cache invalidation, a streaming protocol implementation with transport/state APIs, a configuration migration system with schema consumers, and a backup catalog with restore/retention behavior. These are briefs, not six validated independent samples. Existing kernel names are not provenance for new tasks. Independently author implementations, integration tests, issue histories and domain decisions; do not stretch P2D-O stubs into nominally independent forks or reuse P2B outcomes for tuning.

A family is an independently authored repository/problem lineage with a distinct operational contract and causal task design, not a file name or AST. Shared source ancestry, substantive oracle generators or author templates must be recorded. Merge correlated lineages into one analysis cluster where independence cannot be defended. Author/style effects should be balanced across splits; if one author wrote everything, report that dependence explicitly. Split by lineage and generator before policy development. Freeze test access; public author-visible qualification is not blind held-out evaluation.

## Required task package

Each repository should already work: documented APIs, real public tests, multiple interacting modules, example data, build/check commands and reachable Git history. Terminal tasks should require maintaining existing behavior while changing at least two genuine components where domain behavior warrants it; line/file counts alone are not realism criteria. Avoid gratuitous multi-file edits to satisfy a quota.

History should contain actual earlier requests, design alternatives, approved decisions, implementation/test changes and authentic failed attempts with tool-output provenance. Intervening work should alter useful project state, not just repeat “maintenance” sentences. Provide source snapshots and actual commit fingerprints for observations. Reviewers must explain why a relevant decision was or was not recorded normally. Never remove tests or hide Git to favor memory.

For each base task, pair source placements where plausible: (a) a normal current design note/test/example, (b) a superseded but reachable Git artifact, (c) a transient user preference genuinely observed earlier but not recorded in normal project artifacts, (d) an available source endpoint/local recorded service response, and (e) a never-supplied requirement requiring clarification. Not every task naturally supports every variant; mark inapplicable rather than fabricate a scenario. Variants, horizons and reader repetitions remain repeated conditions within a family.

Include an explicit **design-note counterfactual**: commit a short competent note through ordinary development and make it accessible to all arms. Include tasks whose answer is already in current code, tasks with irrelevant memory, stale/misleading histories, and missing-source tasks. A notebook must be permitted to retain the complete relevant observation stream under measured storage/read budgets. Give all arms equal observation and acquisition rights. Record human writing/maintenance effort and annotation uncertainty, rather than treating a carefully curated note or typed record as free.

Known-good patches, independently authored alternatives, unchanged state and targeted near-correct mutations should validate executable oracles. Include invariant-preserving reorderings and implementation diversity; reject lookup-only solutions using hidden generated instances with frozen seeds. Protect tests and success verdicts from the candidate. Domain-specific input contracts must distinguish invalid inputs, ambiguities and true contradictions. A failed infrastructure import is not interchangeable with an agent-caused broken package.

## Sample-size strategy and uncertainty

There is no defensible fixed sample count from P2D-O's six constructed kernels or its known-program pass rate. The earlier 30-family proposal and numerical success thresholds are not adopted. Plan a disjoint pilot, with independent domain review and no reuse as final test data, to estimate baseline success, family-level heterogeneity, paired discordance, missingness and full-cost variance. Pilot data are development information, not confirmatory results.

Before viewing held-out outcomes, the stakeholder must specify an acceptable absolute success floor S_min from actual deployment consequences, an allowed loss margin delta from failure severity/tolerance, and a minimum useful economic gain g relative to implementation/maintenance cost. Document their rationale and sensitivity ranges. If these cannot be justified, restrict the next study to descriptive outcomes; do not invent precision through arbitrary percentages.

Use prospective simulation over paired family clusters to choose the number of independent families needed for desired precision/coverage and power at S_min, delta and g. Preserve correlation among tasks, source variants, horizons and seeds. Examine heavy-tailed costs, zero successes, author effects and exclusions. If available independent families cannot support the design, recruit more before test access, simplify the estimand, or stop. No sample-size increase in response to a borderline held-out result. More variants or seeds do not substitute for more independent families.

## Outcomes and comparisons

Primary executable success: the actual proposed patch passes trusted regression and new behavior tests, respects authorized edit/side-effect constraints, and finishes within the registered aggregate budget. Reject universal abstention on answerable tasks. Clarification success has a separate denominator and requires an appropriate missing-information request without prohibited edits. Partial test passes are diagnostic, not task success.

Report constraint violations separately by predeclared severity/type and exposure denominator; report stale-decision actions, missing-source hallucination, project contamination, repeated failed work and public-test damage. Do not invent a post-hoc severity-weighted score. Zero observed violations is not a zero-risk guarantee.

For future approved model work, total operating cost includes formation (human or automatic), maintenance, writes/indexes, reads/search/assembly, source reacquisition, reader/model input/output/cache costs, tool execution, failures/retries and setup amortization. Report raw CPU/time/storage/bytes/tokens/annotation minutes and dated monetary assumptions separately. Evaluation overhead is a separate ledger. Unknown components stay unknown, not zero. Report both no-amortization and justified use-volume scenarios. All attempted trajectories contribute costs; zero success makes cost per success undefined/infinite as preregistered, never a favorable zero.

Choose the primary comparison before held-out execution: existing runtime B2 versus a fully specified strong notebook B1 for incremental memory-runtime value. B0 establishes repository recoverability and B3 tests reacquisition as a competing explanation. A notebook-versus-B0 benefit alone cannot establish the value of B2. Use identical readers, allowed sources, limits, task snapshots and random seeds; counterbalance execution order. Separate native representation accounting from matched-content diagnostics. Report source-availability strata and their paired interactions rather than one pooled winner across artificial source mixtures.

Prospective joint gate: one-sided confidence lower bound for success >= S_min; paired success-difference lower bound > -delta; full-cost-per-success ratio upper bound < 1-g against the prespecified reference. Confidence level and multiplicity plan must be registered with the pilot-based design. Failure to clear a bound can be inconclusive; it is not proof of no benefit. Descriptive analysis is primary until these choices are justified. No agent/model experiment or numerical gate is run now.

Use equal-weight family-level paired estimates as the primary estimand, with task-level micro rates secondary. Cluster uncertainty at the highest shared lineage/generator unit, retaining all variants/seeds together. Evaluate bootstrap or randomization-based interval behavior in pilot simulations; do not use an independent-case binomial interval over correlated variants. Few clusters warrant descriptive ranges and explicit uncertainty, not strong significance claims. Use one primary comparison; any additional confirmatory comparisons require predeclared multiplicity control.

Failures from budget exhaustion, wrong edits, stale choices or agent-caused test breakage count as failures with costs. Infrastructure-invalid attempts remain in an immutable ledger; freeze cause attribution, symmetric retry allowance and maximum tolerable missingness before evaluation. Retain original and retry costs, report worst-case bounds, and block claims when unresolved missingness changes the conclusion. Never exclude a difficult case because a policy failed it. Source unavailability is a task condition, not automatically an infrastructure exclusion.

## Independently reviewable gates

| Gate | Required evidence | If unavailable |
| --- | --- | --- |
| R1 scope/authoring | New authorization, independent repository/domain authors or explicit single-author limitation, source and lineage plan | Do not claim independence; retain engineering status. |
| R2 realism/access | Reviewer reconstructs facts using normal tools; validates note counterfactual and genuinely transient/absent cases | Repair or reject tasks before policy outcomes. |
| R3 oracle/containment | Resolved API semantics, correct alternative patches, held-back mutation coverage, real protected evaluator and resource isolation | No arbitrary patch or agent execution. |
| R4 controls/cost | Frozen writers, notebook/runtime equality, complete source rights and measured accounting boundaries | No comparative economic claim. |
| R5 registration/power | Justified thresholds or descriptive-only choice, independent-family feasibility, fixed splits and immutable hashes | Stop, narrow or obtain more independent material. |
| R6 separate experiment approval | Explicit reader/provider/scaffold, exposure and currency/token/call/retry/time limits if models are involved | No model/agent dispatch. |

No gate above was completed merely by writing this plan. Stop after P2D-R.
