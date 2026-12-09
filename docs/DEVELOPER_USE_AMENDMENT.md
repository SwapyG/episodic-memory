# Prospective supervised developer-use amendment

2026-12-05, Australia/Perth. **Owner approved prospectively**, subject to the
explicit conditions and privacy gate recorded in the [execution report](P5B_SUPERVISED_EXECUTION.md).
The original proposal and pending fields below are preserved as written; the
owner's subsequent authorization is the controlling decision for this session.
This prospective amendment would permit a single-arm, supervised development
session; it does not alter [P5A](P5A_PRIVATE_ALPHA_PROTOCOL.md), its
[observation template](P5A_SESSION_OBSERVATION_TEMPLATE.md), or historical
results. The existing no-model rule and resource gates continue until the owner
explicitly approves applicable changes. No controlled comparison is proposed.

## Established facts and active boundaries

The owner selected Click, approved the local feature contract for future use,
and authorized this documentation transition; implementation and additional
model sessions are **not yet authorized**. The
[P5B qualification](P5B_EXTERNAL_REPOSITORY_QUALIFICATION.md) records the
pinned revision, actual test baseline, reproduction and empty isolated store.
The P4C experiment is closed; its read-isolation and cost findings are historical
evidence, not a requirement for comparative-arm isolation in ordinary
development. Privacy and expenditure risks still need their own controls.

Earlier phase-only stop instructions in AGENTS are preserved in Git history
and their reports; later explicit owner authorizations superseded their scope
for later work. Historical no-model, research freezes and stop conditions were
never retroactively changed. Current task restrictions take precedence over
standing publication permission. Permanent privacy, correctness, resource,
project-isolation and honest-reporting requirements remain in AGENTS.

## Exact record for human review

The owner-provided clarification changes only the final sentence of the P5B
proposal, explicitly identifying **existing default formatting behavior**.
Pinned `docs/documentation.md:212-272` documents default reflow and the
standalone `\b` escape; `tests/test_formatting.py::test_basic_functionality`
checks reflow, preserved lines and indentation, and marker removal. The public
source contains no apparent personal or credential data. Source labels remain
caller assertions, not authenticated provenance. The original proposal is
preserved in the [P5B report](P5B_EXTERNAL_REPOSITORY_QUALIFICATION.md).

Proposed `memory_record` arguments, **not written and not yet approved**:

```json
{
  "record_id": "click-3016-compatibility-v1",
  "kind": "requirement",
  "text": "A help paragraph preceded by a standalone \\b line must remain unwrapped, with its explicit line breaks and indentation retained and the marker removed. Under existing default formatting behavior, ordinary paragraphs continue to reflow single newlines.",
  "source_ref": "pallets/click@08b803cf32ceb2ae6a772c62d5da42757a897d44 docs/documentation.md:212-272; tests/test_formatting.py::test_basic_functionality",
  "reviewed": true
}
```

After explicit human approval of these exact arguments **and** authorization
of manual operation, use the four remaining onboarding calls in order:
`memory_record`, literal `memory_search` with `{"query":"unwrapped"}`,
`memory_inventory` with `{}`, and `memory_inspect` with
`{"record_id":"click-3016-compatibility-v1"}`. Verify content, state, source,
project and verification scope against current source; close the owned
process and verify exit. A failure consumes a call; stop if the budget is
exhausted. No checkpoint, reset or additional record.

## Proposed operating terms

- **Project:** `/Users/swapy/Developer/memory-pilot/click`, branch
  `pilot/p5b-click-3016`, initial revision
  `08b803cf32ceb2ae6a772c62d5da42757a897d44`; use reviewed source-tree
  launcher and its separate project-local store. Preserve original research
  source, tests, configuration, database and user edits.
- **Task:** the local opt-in `preserve_newlines` interpretation of Click
  #3016, contract `P5B-CLICK-3016/v1`. The owner has approved this local
  interpretation, not upstream acceptance. Permitted changes:
  `src/click/formatting.py`, `src/click/_textwrap.py` only if needed,
  `tests/test_formatting.py`, `docs/documentation.md`, `CHANGES.md`.
  No parser/core architecture, dependency or frozen-oracle changes. Run the
  frozen 23-case oracle, existing formatting tests and default suite; review
  compatibility and final diff. Stop when work is complete.
- **Operations:** source/Git investigation, local edits and reviewed local
  tests. No upstream interactions, push, release, network dependency acquisition
  or additional autonomous sessions under this proposal. Use ordinary source,
  Git, reports and notebook freely; do not manufacture memory calls or sessions.
- **Provider/exposure:** propose OpenAI/Codex only, with public Click source,
  approved memory and necessary sanitized task output exposed to the provider.
  No unrelated private files, credentials, original memory content or personal
  logs. A policy instruction alone does not enforce read isolation; current
  sandbox has not established complete confidential read confinement. Do not
  launch if effective tool access or data exposure cannot be accepted and bounded.
- **Identity:** record actual local process/session ID, client version, requested
  model/settings and resolved model if available. Backend revision may remain
  unknown; immutable model identity is not an ordinary correctness prerequisite.
- **Proposed resources:** one supervised session, at most 60 minutes and eight
  memory calls including errors, with owner-observed counts and timer; stop at
  the first limit. These are manual limits, not a proven hard token/currency cap.
  No added API credits or automatic fallback/retry. Additional work needs
  authorization if the session limit is reached.
- **Hard admission decision:** P5A requires approved provider/data exposure,
  currency cap, token/call/retry/time limits, rate basis and demonstrated
  pre-dispatch admission/stop controls. AGENTS requires worst-case reservation
  and reconciliation for paid work. Such hard token/currency admission and
  reliable remote cancellation have **not been demonstrated**. The owner may
  explicitly decide prospectively whether to accept ordinary plan usage with
  unknown billing, token usage, provider retries and possible charges after
  local cancellation, instead of that admission requirement for this one
  bounded session. No subscription, timer or local kill guarantees a remote
  cap. Without that specific decision or demonstrated controls, do not dispatch.
- **Memory:** human reviews and explicitly approves each exact write or
  supersession and its source/sensitivity before dispatch; no checkpoint or
  reset without separate permission. Scope fields do not verify factual truth.
- **Evidence:** only approved sanitized counts, source locators, test results,
  interventions, retrieval attempts/misses and measured times in an ignored
  local receipt directory; no hidden reasoning, personal messages or raw
  transcript capture. Proposed disposition review within 30 days after closure;
  the owner must approve path, fields, retention and handling of backups/client
  transcripts. Keep ordinary engineering, memory administration and observation
  intervals distinct; unknown tokens, billing and time are `NOT_MEASURED`.
- **Intervention/stops:** owner can stop at any time; stop on exposure outside
  scope, privacy or original-store impact, stale information used without
  review, safety defect, unexpected access, unavailable required controls,
  denied authorization, resource boundary or user withdrawal. Local shutdown
  does not prove remote cancellation.
- **Completion:** frozen oracle and required regression suites pass, preserved
  compatibility is reviewed, permitted diff is reviewed, actual outcomes and
  limitations are reported. Failures are retained; no causal efficiency,
  token-savings, commercial or superiority claim follows.

## Consolidated owner authorization sheet

These are distinct decisions; none is implied by this document or silence.

1. **Human record review:** approve the exact JSON text/source above and manual
   four-call onboarding, or specify corrections. No `reviewed=true` write first.
2. **Privacy and evidence:** approve provider exposure, actual effective
   permissions, exclusions, local receipt location/fields and retention; address
   the unverified read-isolation risk before launch.
3. **Resources:** approve specific limits and either demonstrate hard admission
   with a rate basis or expressly accept the scoped alternative and its unknown
   potential remote cost/retry/cancellation risk. This is a prospective exception,
   not a claim that costs are zero or bounded.
4. **Execution:** explicitly approve the supervised operating amendment and
   implementation in the named files after onboarding. Platform approvals remain
   separate. Checkpoints, reset, push and upstream interaction remain withheld.

Current state: **BLOCKED at owner review and operating authorization**. No
additional model session or implementation was launched in this transition.
