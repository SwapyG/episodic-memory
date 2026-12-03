# Private-alpha session observation — blank template

Schema `p5a-observation/v1`; use only after the owner authorizes the selected
project/session under [protocol v1](P5A_PRIVATE_ALPHA_PROTOCOL.md). This file
is a reusable blank worksheet, **not observed evidence or launch permission**.
Copy into the approved ignored local evidence directory; do not fill or commit
private pilot observations here. No automatic interception/export is implied.

Use `PENDING` before observation, `NOT_MEASURED` for missing measurements and
`NOT_APPLICABLE (reason)` when inapplicable. Zero requires an observed zero.
Use actual timestamps/timezones, never invented dates. Rows have stable IDs;
later corrections go in the annotation section. Keep raw secrets, private
reasoning, personal chat and unnecessary payloads out of all fields.

## Before execution — owner approval

| Field | Value |
| --- | --- |
| Pilot / task / session IDs and operator identifier | PENDING |
| Protocol/amendment version; launch approval reference | PENDING |
| Approved project alias/root reference and store ID | PENDING |
| Actual Git HEAD; index/tracked/untracked status and excluded files | PENDING |
| Reviewed runtime source commit; interpreter/version; launcher argv/cwd reference | PENDING |
| Actual process identity if observed; seven tools/scope/store verification | PENDING |
| Independent engineering objective and permitted file changes | PENDING |
| Authoritative requirements/locators; applicable known requirement IDs | PENDING |
| Existing decisions; pending-list source and applicable items | PENDING |
| Predeclared completion/failure criteria and trusted test commands | PENDING |
| Permitted memory reads; content-review/write approval rule | PENDING |
| Checkpoint save/resume permission (separate; default withheld) | PENDING |
| Evidence field/path/retention permissions and resource balance | PENDING |
| Owner start authorization reference and actual start time/timezone | PENDING |

## Observable operations — add only actual rows

Record each dispatch, including failure/retry; do not copy full output by
default. `tool_data` versus `wire` bytes must be labelled; do not mix them.
No MCP call is mandatory merely to populate this table. Ordinary Git/search,
source consultation and notebook work must also be visible when performed.

| Row/order; observed time | Operation/name and information need | Outcome; typed error/replay/new write | Scoped IDs; returned/scanned counts; cursor/exhaustion | Source actually consulted; review reference | Duration ms and byte scope/count, or NOT_MEASURED |
| --- | --- | --- | --- | --- | --- |

## Continuity and relevance — owner annotations linked to evidence

Use one row per applicable requirement/pending item, even if missed. Do not
construct the denominator afterward from successful retrievals. Separate
source availability from actual consultation; record whether it preceded
memory retrieval or action. Relevance is not factual truth.

| Known item ID; authoritative source | Applicable/revised with reason | Recovered/missed/obsolete/unresolved | Memory row/ID and ordinary source actually used | Consequential decision/action; source review before it? | Evidence and uncertainty |
| --- | --- | --- | --- | --- | --- |

For each returned `(call row, record ID)` occurrence, where assessed:

| Call row; record ID | Relevant / off-target / unresolved | Source-grounded reason; historical/current distinction | Useful convenience or ordinary recovery sufficient? | Reviewer/time |
| --- | --- | --- | --- | --- |

## Human burden and interventions

Track stopwatch intervals with nonoverlapping primary categories: source
review, notebook, memory administration, ordinary search, intervention or
other engineering work. Secondary tags may overlap but must not be summed
again. Human time is distinct from tool/model latency. Missing timing stays
`NOT_MEASURED`; record coverage and pauses instead of reconstructing time.

| Interval ID; actual start/end or measured seconds | Primary activity; secondary tags | Measurement method; pauses/exclusions | Assistance/recovery reason and result; related rows |
| --- | --- | --- | --- |

## Session end — actual outcome, not a success narrative

- Actual end/timezone, elapsed block time and resource balance: PENDING
- Task outcome complete/partial/failed/unknown, unmet criteria: PENDING
- Exact test commands, pass/fail/error/skip counts, sanitized evidence locators: PENDING
- Useful and unsuccessful memory operations, with row references: PENDING
- Reviewed new writes/replays/supersessions and source/sensitivity review: PENDING
- Notebook changes; actual current-ID mapping or unchanged: PENDING
- Checkpoint approval, actual ID/generation/state comparison or reason omitted: PENDING
- Stale refusals and explicit reconciliation; never claim restoration: PENDING
- Pending work and authoritative handoff source: PENDING
- Actual shutdown/process exit verification: PENDING
- Ordinary-source recoverability, additional review despite retrieval: PENDING
- Friction, incorrect assumptions/actions/retries, continued-use preference and reasons to discontinue: PENDING
- Stop-trigger incidents, classification/evidence/uncertainty and owner action: PENDING
- Observation gaps, unavailable evidence and NOT_MEASURED quantities: PENDING

## Summary counts — use protocol denominators

| Quantity | Observed numerator/denominator or count; coverage/gaps |
| --- | --- |
| Successful setup / attempts; verified fresh launches / attempts | PENDING |
| Empty active searches / successful searches; search errors / attempts | PENDING |
| Relevant / assessed returned occurrences; assessed / all returned; unresolved; unique IDs | PENDING |
| Inventory attempted/successful pages, empty-with-continuation pages; inspection attempts/errors | PENDING |
| New records, replays, rejected writes, supersessions, notebook updates | PENDING |
| Checkpoint saves/resumes attempted/succeeded; refusals by type | PENDING |
| Correct known requirements / assessed applicable; assessed / known; pending-work equivalents | PENDING |
| Source-verified consequential decisions / observed decisions; unknown count | PENDING |
| Interventions and sessions needing assistance; human timed seconds/coverage | PENDING |
| Local timing/bytes by scope; model tokens/latency/currency | PENDING; model measurements NOT_MEASURED under no-model scope |

At pilot close, record CONTINUE / REVISE / STOP / INSUFFICIENT EVIDENCE with
supporting and negative evidence, safety precedence and owner judgement.
That decision recommends a next action; it does not authorize more work.

## Later annotations and disposition

| Annotation ID; actual date/reviewer | Prior row(s) | Correction/interpretation and source; retain original observation | Owner-approved action/retention decision |
| --- | --- | --- | --- |

No silent relabelling or invented completeness. Keep receipts separate from
memory content; hash only reviewed sanitized artifacts if specifically approved.
Backups/transcripts/OS copies remain separate. Deletion/reset is not authorized
by this worksheet; accidental sensitive retention triggers suspension and
owner-controlled incident review.
