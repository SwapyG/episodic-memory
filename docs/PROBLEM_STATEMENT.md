# Problem statement

## Purpose and initial evidence

Long-horizon coding work spans context-window transitions, process restarts, changing repositories, and delayed requirements. Losing a negation, an unresolved failure, or a decision's rationale may cause repeated work or incorrect edits. Retaining everything also consumes resources and may expose stale or distracting information. These are motivations to investigate, not measured effects in this project.

On 2026-11-16, local inspection found only `.git`, no tracked project files, no commits, and unborn branch `master`. There was no runtime, test suite, benchmark dataset, or historical experiment available in the repository. No external or historical repository was inspected. Phase 0 creates design documents only and makes no API calls.

## Objective

For a declared workload distribution D and policy p, minimize total inference and memory-processing economic cost per successful task, subject to success rate at least tau. Fix tau before evaluating a workload; it is a stakeholder decision, not an inferred universal constant.

For N attempted tasks with binary verified outcomes y_i:

`J(p) = (sum_i C_i(p) + A(p)) / sum_i y_i`

`success_rate(p) = sum_i y_i / N >= tau`

C_i includes agent calls, extraction, compression, retrieval, reconstruction, retries, and relevant local resource cost. A is declared amortized setup/preprocessing cost over a specified deployment volume; report both raw setup and alternative amortizations. Zero successes makes J infinite, not zero or undefined silently. Failed and budget-exhausted attempts remain in the numerator and denominator of the success rate.

Also report total cost per attempt, success count, input/output tokens, cached tokens, CPU time, wall time, peak memory, storage, and energy only if measured. Monetary conversion of local resources is a scenario with published rates, not a paid invoice. Keep benchmark-oracle costs separately itemized and disclose whether included in reported end-to-end totals.

## Research boundary

An episode is a bounded task/session history with ordered source events and durable continuation state. A memory record is a provenance-linked representation of one or more events, such as a verbatim requirement, decision, observation, or provisional summary. A context bundle is a bounded selection presented to an agent for a particular task and repository state. Retrieval does not make a record true.

Investigate what to retain under uncertain future tasks; when to preserve, retrieve, compress, or discard; restart continuity; full memory economics; cache and ordering effects; task-conditioned selection; stale/negated/contradictory facts; and objective task-success evaluation.

The initial system is a local Python library with an optional process-invoked CLI and SQLite FTS5 persistence. It must operate without a continuously running process or a model. Interfaces allow future agent and tokenizer adapters without assuming a provider or fixed context size.

Out of scope: implementing a coding agent, training a foundation model, UI, deployment, distributed storage, automatic cross-project sharing, paid Phase 0 experiments, and claims of universal memory quality. Infrastructure for KV caching is relevant context but is not itself a semantic memory baseline.

## Assumptions to test

- Coding tasks can supply stable project, episode, and event identifiers and an explicit repository revision or content fingerprint.
- A bounded, useful portion of continuity information can be represented without model-generated extraction.
- Some tasks have deterministic executable success oracles; their coverage is imperfect and must be audited.
- Each supported SQLite build must provide FTS5. Phase 0.5 verified basic in-memory FTS5 on one local build only; Phase 1 must test each claimed supported environment.
- Local users control the machine and data. A malicious host and secure forensic erasure are outside the initial guarantee.

Success in Phase 0 means a coherent, reviewable, testable plan. It does not establish that memory improves agents.

Phase 0.5 narrows the minimum implementation to explicit event lineage, record retrieval, bounded context and restart state. It does not include governance/audit infrastructure. Research cost accounting, temporal inference and model-based transformations are optional later studies. See [requirements](REQUIREMENTS.md) for finalized initial limits and [roadmap](IMPLEMENTATION_ROADMAP.md) for P1A–P1D stop gates.
