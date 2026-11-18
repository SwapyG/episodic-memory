# Research hypotheses

All claims below are untested. These are optional later research studies, not requirements to add inference, validity intervals, conflict detection or scientific evaluation infrastructure to the minimum Phase 1 runtime. Mandatory Phase 1 automated correctness tests are specified separately in [requirements](REQUIREMENTS.md). No project result, novelty, or improvement is asserted. A beneficial outcome must satisfy both the predeclared success criterion and the cost criterion; fewer tokens alone is insufficient. See the benchmark protocol for paired designs, confidence intervals, and decision rules.

| ID | Falsifiable hypothesis | Null / counter-outcome | Experiment and key confound |
| --- | --- | --- | --- |
| H1 | Task-conditioned lexical selection reduces cost per success relative to recency and static summaries while meeting tau and the success-loss margin delta. | Cost ratio is at least 1, or success feasibility/noninferiority fails. | Paired delayed-requirement tasks at equal context caps; ablate task query. Query quality may encode privileged answers. |
| H2 | Preserving critical constraints verbatim improves constraint-sensitive success over compressing all retained content, at an agreed cost envelope. | Success difference is nonpositive, or the cost envelope is exceeded. | Negation, exact identifier, numeric boundary fixtures; keep the extraction input identical. Labels identifying “critical” information must come from allowed caller input, not oracle answers. |
| H3 | Explicit validity and supersession reduce stale-state errors without unacceptable success loss or processing overhead. | Stale error difference is nonnegative, or feasibility/cost constraints fail. | Changed-file and superseded-requirement tasks; ablate temporal metadata. Recency and revision differences must be balanced. |
| H4 | Durable checkpoints improve successful continuation after forced process restarts compared with history replay under the same total budget. | Success does not improve, or costs exceed the accepted envelope. | Paired restart boundaries; include checkpoint creation and replay costs. Do not give only one arm access to external task state. |
| H5 | Compression amortizes its full cost over repeated future uses at some observed reuse count while maintaining acceptable success. | No tested reuse count reaches lower cost with acceptable success. | Sweep preregistered reuse counts and task shifts; charge extraction, validation, reconstruction, and failed retries. Do not extrapolate break-even beyond observed conditions. |
| H6 | Stable prefix ordering lowers billed inference cost under a verified caching backend without unacceptable success loss. | Billed cost does not decrease, cache accounting is unavailable, or success feasibility fails. | Compare stable and relevance-first order under controlled cache states; context position affects model behavior independently of caching. |
| H7 | A hybrid retention policy generalizes better to held-out task families than a tuned single-family policy at equal storage and processing budgets. | Held-out success/cost tradeoff does not improve. | Grouped held-out task families and distribution shifts; account for tuning effort. No claim of universal optimal retention. |
| H8 | Returning conflicting evidence with explicit uncertainty reduces incorrect actions compared with automatic latest-record-wins resolution. | Conflict-related failure rate does not decrease or overall feasibility fails. | Contradictory records and injected unreliable assertions; identical action oracle. Additional context length is a confound to control. |

For H1/H5/H6, a confirmatory cost result requires the upper confidence bound of the paired policy/baseline cost-per-success ratio below 1, alongside the declared success checks. H2/H3/H4/H7/H8 need preregistered primary endpoints and effect margins before execution. Failure to reject a null is not proof of equality. Too few successes or unavailable cache evidence is an inconclusive result, not success.

## Open questions

- Can future task relevance be predicted from caller-visible metadata without overfitting benchmark families?
- What is the value of keeping raw evidence compared with its storage, privacy, and later reconstruction costs?
- Which constraints can be marked critical automatically, and what is the cost of false negatives?
- When should a missing/conflicting fact trigger abstention, source rereading, or a user question?
- How do context position, cached prefixes, provider pricing, and repeated reuse change policy rankings?
- How much task success can executable tests capture, especially for maintainability and underspecified requirements?
- How should policies respond to repository changes that cannot be summarized by a single commit ID?
- How sensitive are outcomes to caller-supplied memory quality, model family, and workload distribution?

Adverse or null results are publishable outcomes. Historical episodic-memory experiments, if later supplied with permission, require provenance and independent reproduction before they support any hypothesis.
