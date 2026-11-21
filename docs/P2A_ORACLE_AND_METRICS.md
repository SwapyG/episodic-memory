# P2A exact oracles and metrics — p2a-1

These are closed-world synthetic evidence metrics, not agent task-success metrics. Source declarations, final state and ownership are independently interpreted from manifest chronology; scoring never invokes retrieval, assembly or the selected baseline. An item earns required credit only when its ID, exact text, kind, polarity, state, fingerprint, source reference/span and explicit supersession metadata agree, it is active/current/same-project, and it is not a duplicate. Unknown, altered or mislabeled records do not earn credit. Hidden expected text is independently declared and checked against source declarations; semantic truth is not inferred.

Let R be required IDs (including declared unavailable IDs), C the required-constraint subset, L the declared relevant set, E the set of exact valid returned required evidence, S the number of offered records, and G the declared conflicting groups.

| Metric | Numerator / denominator |
| --- | --- |
| Required evidence recall | `|E intersect R| / |R|`. Missing/unanswerable required IDs remain in the denominator. |
| Constraint coverage | `|E intersect C| / |C|`. Constraints are explicit oracle labels, not text-inferred. |
| Irrelevant rate | Offered records outside L or foreign-project / S. Duplicate offers count as offered records and incur fidelity errors. |
| Superseded-current rate | Offered records whose independent final state is superseded / S. |
| Stale-current rate | Offered records whose independent fingerprint is non-null and differs from task fingerprint / S. |
| Project-violation rate | Offered records with foreign top-level project or a source belonging to another project / S. Same-ID collisions do not earn target-project credit. |
| Fidelity-error rate | Invalid/duplicate record assertions plus malformed-data errors / offered records plus one sentinel if the envelope itself is malformed (malformed records are already in the offered count). This is a diagnostic, not a semantic accuracy score. |
| Contradiction representation | Groups whose every member is in E / number of declared groups. No groups means undefined, not full coverage. |
| Byte-budget compliance | Indicator that a returned payload's actual UTF-8 bytes fit, or a failure returns no usable payload / one applicable attempt. Does not imply adequate evidence. |
| Mandatory overflow correctness | On applicable pinned cases, exact expected RequiredContextOverflow, no payload, and independently reconstructed required-byte diagnostic / one pinned case. Frozen overflow cases have empty queries and budget 1; omission ambiguity is absent. No pins means undefined. |
| Candidate truncation | `(eligible FTS matches - considered candidates) / eligible FTS matches`; undefined for zero matches and nonlexical baselines. |
| Recovery correctness | Exact fresh-process continuation/generation/boundary/later-event sequences and wording / one applicable interrupted case. Shared runtime diagnostic, not a baseline advantage. |
| Bundle stability | Byte-identical payload/status/diagnostics across two identical calls / one applicable case. |

The denominator is always exported, including zero. Undefined rates are JSON null and blank CSV values, never silently 100%. Overflow has zero recall for nonempty R, but offered-evidence rates have denominator zero; reporting overflow/status separately prevents these nulls from masquerading as good precision. Inapplicable baseline/case pairs have no metric scores and are counted explicitly.

Strict `fidelity_success` requires an OK payload, all required evidence and all conflict sides, no irrelevant/current-state/ownership/fidelity violations, budget compliance and correct recovery where applicable. An empty negative-control case succeeds only by returning no evidence. A missing-evidence case cannot succeed. Correct mandatory overflow can pass its contract metric while strict fidelity_success is false. `agent_task_success` is always NOT_MEASURED; recall is never substituted for task execution.

For each baseline/metric, macro is the arithmetic mean of defined case rates with defined-task and applicable-task counts. Micro sums all numerators and denominators and divides only if the total denominator is nonzero. These are separate summaries; never average individual ratios and call that micro. All attempted applicable cases remain in strict-fidelity denominators. No confidence intervals, hypothesis tests, effect-size superiority or scientific feasibility claims are made from smoke data.

Serialized bytes are actual output bytes, reported per row (null when there is no payload). Latency is raw perf_counter_ns elapsed time per repetition, stored outside deterministic score artifacts and bound to their hash. Bytes are not tokens; no tokenizer, prompt cache, KV cache, model cost or economic cost per success is measured. Zero API spend is an execution constraint, not evidence of zero computational cost.

Result rescoring verifies hashes/protocol binding, experiment configuration, complete case/baseline coverage, byte counts, applicability and independently recomputed scores/aggregates. `complete.json` contains hashes of emitted JSON, CSV, observations and Markdown files; an incomplete directory is not a successful artifact set. Hashes detect accidental modifications, not malicious joint rewriting of code, truth and hashes. Tests mutate predictions, metadata, expected data, hashes and score outputs; known-wrong predictions must lose credit.
