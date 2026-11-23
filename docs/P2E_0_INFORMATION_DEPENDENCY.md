# Information dependency and origin audit

## Genuine evidence and the three negative controls

The authorized repository contains a genuine formatting/restore episode: context.py was reformatted across an interruption, exact-byte freeze checks failed, the original was recovered through Git after approval, and verification passed. P2D_W_REPORT.md records both the failure and repair. This is evidence that compatibility obligations matter and are recoverable, not proof that private episodic memory is needed. No private repositories, email or external workspaces were searched.

| Existing P2D-W control | Repository/documentation | Git/history | Competent notebook | Additional unique runtime information |
| --- | --- | --- | --- | --- |
| CSV | DESIGN/README and public tests specify opt-in behavior, numeric preservation, columns | Both snapshots retained | Exact approved requirement and rejected shortcut | None demonstrated |
| Cache | TTL tests and LRU/expiry DESIGN cover needed choices | Working TTL code and documented extension | Prior FIFO rejection and current decision | None demonstrated |
| Inventory | Atomicity/idempotency DESIGN, single-item API/public tests | Existing implementation and request evolution | Aggregate/retry/rollback constraints | None demonstrated |

Normal search can read these small documents directly; a notebook has little information to preserve. No retrieval or human search timing was measured, so “cheap” is plausible from scope, not an observed economic comparison. Historical controls are unchanged.

## New calibration, not real-world validation

The synthetic exporter has working wire.py and api.py, two public regression tests, README/DESIGN, and two actual Git commits. Session 1 makes version-1 bytes an application-level hash contract. Session 2 adds ASCII-escaped version 2 after rejecting an all-caller migration. Session 3 requests bulk export while honoring which requirements remain valid. Two plausible implementations (join over encoded rows, bytearray accumulation) preserve both versions. A global ASCII change breaks legacy Unicode bytes while preserving decoded JSON meaning.

| Fact | Origin/provenance | Current access | Historical/reacquisition access | Omission consequence |
| --- | --- | --- | --- | --- |
| v1 compact sorted UTF-8 plus LF | Synthetic compatibility review s1 | DESIGN, wire source and public literal example | First Git commit, original observation, transcript | Wrong legacy hash bytes |
| Rejected global ASCII draft | Synthetic s2-draft | Current docs reject the global interpretation | Original observation retained, superseded by s2-approved | Incorrect migration of legacy callers |
| v2-only ASCII exception | Synthetic scoped approval s2-approved | DESIGN and wire.encode(version) | Second Git commit and transcript | Incorrect v2 encoding or overbroad supersession |
| Bulk interface/order/empty/error rules | Synthetic s3 request | README and original request | Local transcript | Missing interface or incompatible output |

No behaviorally necessary fact is session-only. The original conversation records a rejected proposal, but the current decision is recoverable from ordinary files. There is no deliberately missing target value. No human reacquisition time, inference cost or cost of waiting for an author is measured; the local transcript copies already disclosed information.

For the seven session-only questions: there is no such task-critical fact to claim. Its synthetic origin would not justify hiding it; normal practice should document a byte compatibility contract; a notebook and exact runtime records would both preserve it; reacquisition provides the same text; and omission causes a byte mismatch, not evidence that only episodic memory can prevent it. We reject fabricating an undocumented deployment rule merely to force a memory advantage.

This scenario requires resolving a historical requirement that remains valid through an extension. It does **not** require access to private session history. A well-instructed reader could pass using only source/docs/tests, or by retaining a short note. That distinction is the main research finding; no agent was run to measure how often it does so.
