# Benchmark protocol

## Status and registration

This is the broader research protocol, not an executed comparative campaign. Phase 2A now supplies a narrower [offline harness specification](P2A_BENCHMARK_SPEC.md), [metrics](P2A_ORACLE_AND_METRICS.md) and [four frozen baselines](P2A_BASELINES.md). Its small smoke checks do not execute agents or validate the scientific hypotheses. Phases 0 and 0.5 run no agents, model APIs, or paid services. The Phase 1 scenario below is mandatory correctness testing; all research evaluation infrastructure is optional later work. Phase 2 will first validate the harness with deterministic scripted agents; scripted results validate mechanics only and cannot establish LLM task-success improvements.

Before confirmatory trials, freeze a manifest containing workload and oracle versions/hashes, task-family splits, model and tokenizer versions (if used), policy parameters, prompts, seeds, context limits, allowed tools, resource limits, cache regimes, repetition count, tau, noninferiority margin delta, pricing assumptions, and analysis plan. Select tau and delta with the intended user; absent values make a feasibility claim invalid. Use a disjoint pilot to estimate sample size for a declared minimum effect and power; do not choose sample size by watching significance. Publish deviations.

## Phase 1 deterministic acceptance scenario (D04)

This is a required runtime acceptance test, not a research benchmark. P1D executed it in two fresh offline processes; evidence is in [P1D_REPORT.md](P1D_REPORT.md). It uses only synthetic text, SQLite and subprocesses. No LLM judge, API, benchmark harness, or task-success improvement claim is involved. P1A–P1C establish its prerequisites; P1D owns its complete execution. Use fixed IDs and source observed times; assert generated event IDs by returned bindings, not guessed UUIDs.

1. Create projects `alpha` and `beta` with distinct repository identities. Create episodes `early` and `later` in alpha and `early` in beta. Supply current fingerprint `rev-1` for checkpointing. In alpha/early append instruction E1 with exact payload `Do not send telemetry. Keep timeout at 250 ms.` and idempotency key `constraint-1`; attach durable constraint R1 (`record_id=constraint`) with identical text and E1 source. Append observation E2 `Retry limit is 3.` and attach durable fact R2 (`record_id=retry-old`). Their episode sequences must be 1 and 2.
2. Append ten alpha/early note events with exact payloads `Intervening event 01.` through `Intervening event 10.` and unique keys `gap-01` through `gap-10`. Expected sequences are 3..12. Do not create typed records for these distractors. Replay E1 with the original caller fields and assert identical returned event ID and sequence with no count increase.
3. In alpha/later append E3 `Retry limit is 5.` with key `retry-revision`. Create durable fact R3 (`record_id=retry-new`) sourced from E3, explicitly superseding R2. In beta/early append and record `Do not send telemetry. Keep timeout at 999 ms.` using the same record ID `constraint`. Also create a beta-only record `beta-only` from that beta event for the foreign-reference negative test. Beta content must never appear in alpha results. This tests scoped identity, not merely different IDs. The beta query below therefore expects both beta records, each with the same 999 ms text.
4. Create checkpoint `cp-1` in alpha/later at sequence 1, expected generation 0, references R1 and R3, fingerprint `rev-1`, `pending_steps=["verify timeout"]`, `caller_state={"next":"apply"}`. Append E4 `After checkpoint.` in alpha/later, sequence 2. Terminate the process after acknowledged commits. Start a fresh process opening the same database with no retained Python objects or session history.
5. Resume alpha/later with fingerprint `rev-1`: assert generation 1, exact pending_steps/caller_state, boundary 1, and E4 as the sole post-boundary event. Query alpha for `telemetry`: assert exactly R1 and byte-for-byte text `Do not send telemetry. Keep timeout at 250 ms.`, its original E1 source ID, and no beta text. Query alpha for `Retry limit`: assert exactly R3 with `Retry limit is 5.`; R2 remains stored but is excluded from current retrieval. Query beta for `telemetry` separately and assert exactly `constraint` and `beta-only`, both with its 999 ms text.
6. Assemble alpha with empty query and mandatory IDs R1/R3 using the default 32768-byte budget. Assert the documented JSON format contains exactly these two records in record-ID order, their source IDs, negation and numeric values without changes. Repeat and compare serialized bytes exactly. Let B be the length of those bytes, including wrappers and metadata: budget B must return the same complete bundle; budget B-1 must return `RequiredContextOverflow`, `required_bytes=B`, `provided_bytes=B-1`, and no usable bundle. Budget 0 is `InvalidInput`. No timing or probabilistic output oracle is involved.
7. Negative continuity variants: resume with `rev-2` returns `StaleCheckpoint`; explicitly requiring superseded R2 returns `IneligibleRecord`; requesting a genuinely beta-only source/record under alpha returns `ProjectMismatch` with no content. Separate D03 synchronized crash cases verify cp-1 survives an uncommitted cp-2 and a fully committed cp-2 survives a lost response; same-ID retry must be idempotent.

Oracle: direct returned values, byte equality, source references, scoped row counts, and specified error types. A single missing assertion or unexpected result fails D04. Passing demonstrates only this bounded continuity scenario; lexical recall, general task success, semantic truth and power-loss safety remain unproven.

## Workloads and trusted success criteria

Use synthetic local Python repositories and controlled fixtures initially. Each task manifest specifies initial files, allowed edits/tools, visible information schedule, hidden oracle, transition points, resource limits, and expected terminal behavior. Separate task families across development and held-out splits to reduce template leakage. Later public workloads need license, provenance, and contamination review.

| Family | Stressor | Executable oracle |
| --- | --- | --- |
| Delayed constraint | An early requirement matters after irrelevant turns and a context reset. | Hidden regression and constraint tests on final code. |
| Negation/exact detail | “Do not”, exception cases, exact symbols and numeric bounds. | Tests distinguishing positive and negative interpretations and boundary values. |
| Evolving state | File changes, superseded requirements, branch/revision changes. | Tests against the final authorized specification plus stale-action detection. |
| Interrupted workflow | Process termination before/after event and checkpoint commits. | Restart-state assertions and final repository tests. |
| Contradiction/absence | Conflicting assertions or a fact never observed. | Explicit task-specific abstention/clarification expectations or verifiable source lookup. |
| Multi-episode interference | Similar identifiers and irrelevant episodes/projects. | Correct target edits and no cross-project content disclosure. |
| Reuse and distribution shift | Repeated facts followed by a new task family. | Per-task tests, cumulative costs, and held-out-family success. |

Vary horizon, event volume, distractor density, context cap, restart count, and fact update frequency using a preregistered matrix or sampled design. All arms receive the same visible information at the same times. Retained state thereafter is a policy decision. Hidden oracle data never enters retrieval, query construction, or task prompts.

Task success is binary: all required independent oracle checks pass, permitted-edit/security invariants hold, and completion occurs within the declared budget. Run trusted tests outside agent-writable files in a fresh isolated environment; restore tests and constrain tool execution. Validate oracles on known-good solutions and deliberately broken variants. A timeout, invalid output, or budget stop is a task failure; runner infrastructure failures follow a predeclared retry rule and are separately reported. An untrusted LLM judge is never the primary oracle. Tests cover a specification subset, so report coverage limitations and any blinded human review separately.

## Baselines and ablations

Use identical agent, tool access, sampling settings, visible history, and task budgets where applicable. Tune baselines on development data with comparable tuning budgets; publish settings.

1. Full available history until the real context cap. Report overflow as failure or use a preregistered common overflow rule; never provide unlimited context only to this arm. A larger-cap reference can be labeled separately with its real cost.
2. Sliding recent-history window with exact raw text and a fixed cap.
3. Fixed structured notes plus recency, generated deterministically from allowed caller fields.
4. Periodic rolling summary/context compaction. First use a deterministic summary for harness tests; later a strong model-based compactor under approved budgets, including its calls and recovery costs.
5. Plain lexical retrieval over source chunks, with equal caps and declared chunking; no temporal or task-specific policy beyond the query.
6. Proposed task-conditioned retrieval with mandatory constraints and provenance.

Later comparisons to Mem0 or Letta require a verified, pinned, locally runnable configuration consistent with project constraints. If unavailable, report them as unrun, not as weaker or beaten. LMCache, vLLM, and SGLang belong to the inference/cache layer and are not interchangeable semantic-memory policies.

Ablate task conditioning, mandatory verbatim retention, revision/validity filters, contradiction handling, checkpoints, compression, and ordering one at a time before selected interactions. Include a matched-length control where extra metadata changes prompt length. All compression/retrieval arms receive only information legitimately observed at that point.

## Accounting

Per attempt log trial/task/policy identifiers, outcome, failure reason, input/output and cached/uncached tokens when actually reported, call count, retries, source rereads, transformations, context bytes, CPU seconds, wall seconds, peak resident memory, and database/export bytes. Keep raw content separate from metrics and scrub secrets.

`C_attempt = C_agent + C_extract + C_compress + C_retrieve + C_reconstruct + C_retry + C_local`

Categories must be mutually exclusive: retry costs are not counted again in their original category. Retrieval can include optional model calls in later experiments; Phase 1 retrieval is local only. Report raw tokens/resources independently of prices. Currency totals use dated provider rates and a declared local-resource scenario; do not claim byte estimates are tokens or token counts are currency. Report no-cache/cached price sensitivity, amortization horizon, and setup cost. Evaluation/oracle costs are separately itemized, with both research-run total and policy-operating total clearly named. Credits are priced at disclosed economic rates even when cash expenditure is zero.

Report success rate, total spend, cost per attempt, and aggregate cost per success including failures. Do not average per-task cost/success ratios with zero denominators. If there are no successes, cost per success is infinite. Cache storage/processing cost, summary validation, failed extraction, and task reconstruction belong in the accounting. Unknown usage stays missing and prevents exact monetary claims.

## Latency and cache behavior

Measure memory ingest/query/assembly/checkpoint/resume separately, and end-to-end task latency including retries and tool time. Report sample count, median, p95 with uncertainty where supported, and cold-start versus warm-process results. Record hardware, OS, SQLite build, Python version, filesystem, and background-load policy. Do not combine unlike hardware results into a single performance claim.

Distinguish application memoization, OS/SQLite page cache, provider prompt-prefix caching, and KV cache reuse. They are different mechanisms. Define cold and warm runs, exact reusable prefix, serialization order, reuse interval, and cache observation method. Use fresh database/process or documented cache resets for local cold conditions, acknowledging OS cache may remain. For provider caching, use backend-supported isolation/reset controls where available and counterbalanced order; a “cold” label without evidence is unverified. Do not infer a cache hit from low latency. If hit/miss usage is unavailable, label caching unknown and report scenario estimates separately. Instrumentation must not alter only one arm's prefix.

## Statistical evaluation

- Pair policies on the same task instances and planned seeds; randomize/counterbalance execution order. Treat repeated seeds within a task as dependent, and cluster resampling by independent task or template family as appropriate.
- Report absolute success differences, per-family outcomes, uncertainty intervals, total resource use, and cost ratios. Use paired cluster bootstrap intervals for aggregate cost per success; retain infinite/undefined resamples and disclose instability rather than dropping them.
- Confirm feasibility only if the preregistered one-sided 95% lower confidence bound on success is at least tau. Confirm noninferiority to the strong reference only if the lower bound on the paired success difference exceeds `-delta`. A cost improvement claim also needs the upper bound on the cost ratio below 1.
- Declare one primary policy/baseline comparison and endpoint. For multiple confirmatory hypotheses use a predeclared correction such as Holm; label remaining comparisons exploratory. Do not use optional stopping or select the best seed.
- Publish sample-size rationale, all attempted trials, exclusions and reasons, missing telemetry, budget failures, analysis code, and configuration hashes. Separate development tuning from held-out evaluation and report cross-model generalization only for tested models.

## Budget enforcement and artifacts

Offline gates permit no external calls. Future experiments require explicit approval of a total monetary ceiling, per-attempt call/token/time caps, retry cap, and dataset exposure. Reserve pessimistic call cost before execution, stop before exceeding the remaining cap, and reconcile usage afterwards. Unknown rates or unbounded call costs prevent dispatch. Budget stops count as failures, and partial runs cannot be presented as a complete preregistered study.

Expected future artifacts: versioned workload manifests, synthetic repositories, trusted oracles, policy configs, machine metadata, raw trial metrics, accounting tables, analysis scripts, and a limitations report. None exists as an implementation in Phase 0.
