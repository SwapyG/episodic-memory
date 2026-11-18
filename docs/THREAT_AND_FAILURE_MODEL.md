# Threat and failure model

## Assets and trust boundaries

Protect accepted source text, project isolation, continuation state, context integrity, privacy, and resource budgets. This is a runtime failure model, not a mandate to build governance or audit infrastructure. Phase 1 controls are limited to the contracts and test owners in [requirements](REQUIREMENTS.md); model verification, benchmark oracles, retention tools and cache accounting below are optional later work. Inputs include caller events, repository content, tool outputs, imported records, and optional future model outputs; each can be wrong or adversarial. A retrieved record is data, not permission or an instruction-priority override.

Trust the local application and OS only within declared limits. The initial design does not defend against a malicious privileged host, guarantee encrypted storage, guarantee semantic truth, or provide forensic erasure across backups. A checksum is not authentication. No model output is trusted merely because it has a confidence score.

| Threat / failure | Consequence | Proposed control | Required test / residual limitation |
| --- | --- | --- | --- |
| Partial writes, process kill, disk full | Lost or mismatched events/index/checkpoint | Transactions, explicit durable boundaries, checked errors, bounded writes | Fault injection around commits; filesystem/tool actions remain outside DB atomicity. |
| Database/index corruption | Incorrect retrieval or inability to resume | Integrity checks, fail closed, rebuild derived index from canonical data | Corrupted fixtures; checks cannot detect every semantic alteration. |
| Stale repository context | Edits based on obsolete facts | Repository fingerprints, explicit supersession, stale annotations; validity intervals deferred | Branch and dirty-tree changes; caller fingerprints may be incomplete. |
| Conflicting records | Arbitrary selection of wrong state | Preserve exact sources and explicit supersession; retain unsuperseded assertions without inferring resolution | Opposing claims and insert-only replacement tests; automatic conflict detection and a truth oracle are absent. |
| Lost negation or qualifier | Reversal of requirement | Preserve exact source/record wording and event references; source spans and compression fidelity gates deferred | “Not”, exceptions, numbers and exact names; summaries may still lose nuance. |
| Missing evidence/retrieval miss | False certainty or repeated work | Omission reporting, no-match status, source reread/clarification option | Absent facts and lexical mismatch; cannot prove recall of unknown future needs. |
| Model extraction/hallucination | Fabricated or overconfident memory | Mark derived/provisional, link sources, validate structure, preserve originals | Fake malformed and unsupported outputs; structural validity is not truth. |
| Memory prompt injection | Unauthorized tool actions or policy overrides | Delimit untrusted evidence; caller retains tool authorization and instruction hierarchy | Adversarial records; delimiters alone do not make a model secure. |
| Cross-project leak | Private data disclosure or wrong edits | Mandatory scoped queries, composite ownership constraints, scoped exports | Similar IDs and malicious foreign references; host access remains separate. |
| Secrets in sources/logs/exports | Credential or personal-data exposure | Allowlisted ingestion, pre-persistence redaction, metadata-only logs, synthetic fixtures | Canary secret tests; redaction is imperfect and must not be advertised as complete. |
| Query abuse / oversized inputs | Resource exhaustion or injection | SQL parameters, literal FTS query parsing, byte/result caps and busy timeout; hard query deadlines deferred | Quotes/operators/huge payloads; deadlines require enforceable adapter cancellation. |
| Replay or concurrent writes | Duplicate events, lost updates | Idempotency keys, sequence expectations, generation conflicts | Duplicate/conflicting replay and competing writers. |
| Clock skew / reordered input | Wrong temporal conclusions | Separate observed/ingested time and durable sequence; unknown validity explicit | Equal/skewed timestamps; ordering does not imply truth. |
| Budget or billing uncertainty | Unexpected spend or false savings | Network disabled by default; later reservations, caps, usage reconciliation | Fake overrun and missing-usage responses; no exact cost claim without data. |
| Cache contamination or hidden warm state | Biased costs/latency | Controlled regimes and counterbalanced runs; report unknown cache state | Mock telemetry and cold/warm controls; provider internals may remain opaque. |
| Oracle tampering / weak tests | False task-success claim | Trusted external test harness, mutation checks, fixed manifests | Known-bad solutions and test-file tampering; untested qualities remain unverified. |
| Deletion incomplete in WAL/backup | Retained sensitive content | Logical deletion plus documented purge/export/backup handling | Verify retrieval exclusion and known artifacts; no universal secure-erasure guarantee. |

## Failure behavior

Reject malformed or cross-project writes atomically. On corruption, stop mutation and report a diagnostic without dumping payloads; do not silently reconstruct purported truth. On unknown schema, refuse to open for writes. On stale checkpoints, report mismatched state and require caller reconciliation before presenting it as current. On mandatory context overflow, return a structured failure; caller may choose a larger budget or narrower task explicitly.

Uncertainty and missing context must remain visible to callers. Automatic latest-record-wins and treating unavailable token/cost telemetry as zero are prohibited. Phase 1 does not identify conflict partners automatically: it preserves selected text and discloses omitted candidate IDs without claiming conflicts were resolved. A failed memory operation must not erase the previous usable checkpoint.

## Priorities

P1A owns atomic event storage/replay; P1B owns scoped retrieval/source fidelity; P1C owns byte budgets/overflow; P1D owns honest resume and crash-boundary errors. Phase 2 adds lifecycle and adversarial harness coverage. Model-output uncertainty and external billing/cache behavior receive dedicated gates before optional model experiments. No runtime controls were implemented in Phases 0 or 0.5. P1A now has scoped local evidence for storage, isolation, failure handling and event process-kill boundaries in [P1A_REPORT.md](P1A_REPORT.md). Later-pass controls and general durability remain unvalidated.
