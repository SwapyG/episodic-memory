# P5B supervised developer-use execution

2026-12-06 Australia/Perth. The owner's authorization dated 2026-12-05
prospectively approves one supervised Click session, the exact record and
assistant-executed onboarding, conditional on demonstrated protection of
excluded private data. It accepts ordinary subscription usage for that session
with unknown tokens, billing, retries and remote cancellation; it does not
authorize a paid API fallback or modify historical P5A/P4C evidence.

**Operational onboarding: PASS. Engineering implementation: NOT EXECUTED.
Memory usefulness: INSUFFICIENT EVIDENCE.**

The approved Click root is `/Users/swapy/Developer/memory-pilot/click`,
branch `pilot/p5b-click-3016`, HEAD
`08b803cf32ceb2ae6a772c62d5da42757a897d44`. The previously frozen oracle is
`P5B-CLICK-3016/v1`; no source implementation was attempted. Baseline test
results in [P5B](P5B_EXTERNAL_REPOSITORY_QUALIFICATION.md) are historical,
not newly rerun. No independent fresh model session was launched; this
conversation is not represented as a fresh session.

## Observed onboarding

The approved record text was checked against the pinned public source and
serialized with literal backslash plus `b`, not U+0008. The reviewed current
source launcher was launched for the isolated Click store, PID **89406**,
under the existing network-denied test profile. The process returned all
seven tools and no reset, then performed exactly four owner-authorized calls:

| Call | Result | Response wire bytes / local seconds |
| --- | --- | --- |
| `memory_record` | Approved requirement stored active, exact text and source | 1709 / 0.0042 |
| `memory_search` query `unwrapped` | Exact requirement returned | 2106 / 0.0244 |
| `memory_inventory` | Active ID returned | 1168 / 0.0110 |
| `memory_inspect` | Exact active content and source returned | 1985 / 0.0010 |

All four responses had the correct project identity and explicit scope marking
truth and semantic freshness unverified. No checkpoint, reset, supersession or
additional record was used. The process exited 0 on EOF with no trailing output
or stderr. The four calls exhaust the prior ten-call onboarding allowance; the
separately approved development-session limit is not used. This was
assistant-executed onboarding, not a human-operated dispatch or a development
continuation. Retrieval was an onboarding check, not observed engineering
convenience or proof of cross-session usefulness.

## Privacy gate and remaining work

The active workspace permissions allow reading filesystem root; the approved
Click checkout lies outside workspace write roots and requires platform approval
for writes. Changing cwd does not restrict reads. The tested onboarding profile
denies network and limits writes but has `(allow default)` for reads: it cannot
establish protection of unrelated private files. Existing harmless synthetic
canary evidence in the [P4C decision](P4C_V2_FEASIBILITY_DECISION.md) showed a
working broad-read profile could read a dummy original-private-store canary;
two deny-by-default profiles aborted before producing a usable process. Those
results do not establish what every available sandbox could do, but demonstrate
no usable confidential read confinement for this proposed session. No actual
secret was inspected as a canary. Runtime source and task-specific oracle need
explicit read access; unrelated research workspace data and private paths must
remain inaccessible. Effective permissions of all potential agent tools and
the authenticated fresh client have not been demonstrated.

The owner explicitly requires stopping if meaningful protection cannot be
demonstrated. Therefore no fresh session was launched and the feature was not
implemented. The next action is to arrange an environment or supported client
configuration that exposes the approved Click checkout, reviewed launcher and
task oracle while denying reads of synthetic stand-ins for unrelated private
paths; verify the **actual fresh session's effective tool permissions** before
dispatch. Do not rely on cwd, the onboarding profile, or prompt instructions as
read isolation. Once this condition and platform permissions are met, the
owner's existing authorization covers the bounded session; it does not need
another task selection or routine implementation approval. A new authorization
is needed if scope or safety conditions change. No workaround bypasses the gate.

## Evidence and limits

Executed: `python3 .local/p5b-20261205/onboarding_authorized.py` with platform
approval, plus read-only Git/source/configuration inspection. The script
verified the pinned source files, source-launcher bytes, clean Click worktree,
empty pre-write Click DB, schema integrity and ignored evidence path before
dispatch. Sanitized call counts, timings and process result are at the
owner-approved ignored path `click/.local/p5b-developer-use/onboarding.json`.
No raw conversation or private research memory was copied. Backups, client
transcripts and OS snapshots may retain copies; disposition review is due
within 30 days of session closure, with no automatic deletion.

Model/session identity for a fresh development session, model tokens, provider
retries, billing and human effort are **NOT_MEASURED**. The local CLI was
previously observed as `codex-cli 0.171.0-alpha.13.2`; this is not an attested
backend identity. Model cost is not zero merely because it is unmeasured.
There are no new implementation test results or justified correctness claims.
