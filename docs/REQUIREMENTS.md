# Requirements

Status: Phase 0.5 contracts with P1A/P1B/P1C/P1D implementation authorized and locally tested; see [P1A_REPORT.md](P1A_REPORT.md) and [P1B_REPORT.md](P1B_REPORT.md) for observed evidence. P1C evidence is in [P1C_REPORT.md](P1C_REPORT.md); P1D evidence is in [P1D_REPORT.md](P1D_REPORT.md); Phase 2A offline harness implementation is separately authorized; P2B/campaign execution remains unauthorized. Phase 1 consists of four separately gated passes: P1A storage, P1B records/retrieval, P1C context assembly, P1D continuity. See the [architecture](ARCHITECTURE.md), [roadmap](IMPLEMENTATION_ROADMAP.md), and [deterministic acceptance scenario](BENCHMARK_PROTOCOL.md).

## MINIMUM runtime versus OPTIONAL work

The minimum runtime stores accepted events, attaches caller-supplied typed records to sources, retrieves within a project, assembles bounded exact text, and resumes from durable checkpoints. Required metadata exists only to preserve source identity, ordering, explicit replacement, repository compatibility, and reproducibility. No AI governance system, compliance ledger, audit service, confidence adjudication, or general evidence graph is in scope.

OPTIONAL later work includes retention/deletion/export tools (Phase 2), benchmark harnesses and research accounting (Phase 2+), model/tokenizer adapters (Phase 3), compression, automatic extraction, validity intervals, conflict detection, and cache studies (Phase 4). Ordinary automated correctness tests for every implemented contract are mandatory, not optional. Optional research must not become a prerequisite for basic local memory use.

## Functional requirements

| ID | Minimum requirement | Owner |
| --- | --- | --- |
| F01 | Atomically ingest bounded, exact UTF-8 events with project/episode ownership, ordered sequence and idempotency. Identical replay returns original IDs; conflicting replay fails. | P1A |
| F02 | Store explicit typed records with at least one same-project source event; preserve exact wording. | P1B |
| F03 | Retrieve across episodes within one project using literal-term FTS5, stable ranking, eligibility filtering before result limits. | P1B |
| F04 | Assemble deterministic serialized context under an exact byte budget; mandatory overflow yields no usable bundle. | P1C |
| F05 | Commit checkpoints and resume ordered later events after restart; report stale fingerprints and generation conflicts. | P1D |
| F06 | Preserve negation/numbers verbatim, distinguish caller-declared durable from revision-specific records, and explicitly supersede facts without inferring truth from timestamps. | P1B; assembly enforcement P1C |
| F08 | Validate all initial limits; expose actual byte/result counts and structured failures without storing an operations ledger. No network or model calls. | All passes |

Deferred IDs retained for continuity: F07 retention/export/deletion (Phase 2); F09 research benchmark/oracle infrastructure (Phase 2); F10 optional adapters (Phase 3+). Full transformation lineage, monetary accounting and temporal/conflict inference are deferred portions of the original F06/F08, not Phase 1 obligations.

## Nonfunctional requirements

| ID | Minimum requirement / deferred portion | Owner |
| --- | --- | --- |
| N01 | Python 3.12+ target, local SQLite with verified FTS5, no server/services. | P1A; rerun each pass |
| N02 | Provider-independent contracts with no model dependency. Fake model-adapter tests deferred. | All passes |
| N03 | Atomic mutations, safe reopen, no silent corruption recovery. | P1A; checkpoint crash tests P1D |
| N04 | Automated tests for all meaningful implementation, including failure paths. | All passes |
| N05 | Enforce limits below. Phase 1 does not claim bounded lifetime database growth or a hard query-time deadline; retention quotas are deferred. | All passes |
| N06 | No network, paid APIs, telemetry, or downloads in Phase 1. | All passes |
| N07 | Same-project ownership, no payload logging or committed local/private state. | All passes |
| N08 | Versioned schema/API/serialization and repeatable test fixtures. Research manifests and immutable trial results deferred. | All passes |
| N09 | Report observed evidence and limitations; no unsupported correctness/success claims. | All passes |
| N10 | On-demand local operation without UI, GPU, service, or account. | All passes |

## Initial settings and validation

KiB means 1024 bytes. Measure text using strict UTF-8 encoding; never normalize or truncate payloads. Reject invalid Unicode, booleans masquerading as integers, floats, negative values and unknown configuration keys with `InvalidInput`. Validate settings before opening a writable database and validate requests before mutations. Lower configured maxima apply equally to new requests and replays; a caller can restore a previous valid configuration to replay larger historical input.

| Setting | Initial default / limit | Configurability and boundaries | Owner |
| --- | --- | --- | --- |
| Python | 3.12+ target minimum | Not a runtime setting. Older interpreter is unsupported. Verify each claimed environment. | P1A |
| SQLite | Available Python-linked build with working FTS5 | No version-only promise. Probe create/insert/MATCH and required pragmas on startup/tests. Missing capability is `CapabilityMissing`. | P1A |
| Event payload | 65536 bytes (64 KiB) maximum | Configurable downward, integer 1..65536; cannot raise in Phase 1. Applies to payload only; metadata separately bounded in architecture. | P1A |
| Ingestion batch | 100 events maximum | Configurable downward, integer 1..100; empty batch invalid. Entire invalid batch rejected atomically. | P1A |
| Query | 1024 UTF-8 bytes maximum | Configurable downward, integer 1..1024. Empty/whitespace query is valid and returns no matches. Oversize is `BudgetExceeded`. | P1B |
| Result cap | Default and maximum 50 | Per-query integer 1..configured maximum; maximum configurable downward 1..50. Invalid range is `InvalidInput`. | P1B |
| Context budget | Default 32768 bytes (32 KiB) | Positive integer configurable per request (caller may supply its runtime default). This is a default, not a hard 32 KiB ceiling; caller may explicitly raise it. Counts the entire serialized bundle. | P1C |
| Mandatory references | Maximum 100 raw / 50 distinct | List or tuple; deduplicate and BINARY-sort. Fixed ceilings; oversize is `BudgetExceeded`. | P1C |
| Checkpoint continuation | Maximum 65536 UTF-8 JSON bytes | Fixed combined pending_steps/caller_state ceiling; full unsigned envelope <=98304 bytes; 100 steps, depth 16, 4096 nodes. Oversize is `BudgetExceeded`. | P1D |
| Checkpoint references | Maximum 50 distinct / 100 raw | Same-project active durable/current records; deduplicate and BINARY-sort; fixed ceilings. | P1D |
| Replay page | Default and maximum 100 events | Per-call integer 1..100, bool rejected; explicit cursor and fixed upper boundary, no silent truncation. | P1D |
| SQLite busy timeout | Default 3000 ms | Configurable integer 0..3000; 0 disables waiting. No automatic application retries; cap is wait configuration, not a real-time wall-clock guarantee. | P1A |

Accepted event payload may be empty. Test payload 0, 65535, 65536, 65537 bytes, multibyte UTF-8, and invalid Unicode. Test batch 0, 1, 99, 100, 101; query 0, 1023, 1024, 1025 bytes; result cap 0, 1, 49, 50, 51. For context test 0 invalid and positive budgets one byte below, exactly at, and above the complete mandatory bundle size. Test each setting's lower override and its invalid values, including attempted raises above hard ceilings. Busy timeout tests inspect the configured value and observe controlled lock contention without requiring exact millisecond scheduling.

## Requirements-to-tests traceability

A01–A08 map to the unchanged executed P1A tests; B01–B06 map to executed P1B tests in its report. C01–C04 map to executed tests in [P1C_REPORT.md](P1C_REPORT.md); D01–D05 map to executed tests in [P1D_REPORT.md](P1D_REPORT.md). Every row names one owner. Later passes rerun earlier tests; a pass cannot claim completion based on this table alone.

| Test ID | Requirements | Owner | Required observations, including failures |
| --- | --- | --- | --- |
| A01 | N01, N10 | P1A | Record interpreter/SQLite versions; working FTS probe; simulate missing FTS/unsupported interpreter and return actionable `CapabilityMissing` without creating project state. |
| A02 | N03, N08 | P1A | Fresh schema version 1, reopen unchanged; unknown API contract version rejected; reject unknown newer/older version, mismatched app ID, foreign/nonempty version-0 DB and malformed expected schema as `SchemaIncompatible`; initialization failure leaves no partial tables. |
| A03 | F01, N07 | P1A | Valid project/episode round trips; invalid IDs, unknown owners and cross-project episode attempts fail; direct SQL FK violations rejected. Same episode ID in distinct projects remains isolated. |
| A04 | F01, F08, N05 | P1A | Exact payload/metadata round trip including negation and Unicode; all payload/batch/config boundaries above; invalid last item leaves zero new events. |
| A05 | F01, N03 | P1A | Identical full/partial retry returns stable original IDs and sequences; changed payload or metadata is `IdempotencyConflict`; duplicate keys in one batch invalid; mixed replay/new items commit atomically. |
| A06 | F01, N03 | P1A | Contiguous sequences; stale expected sequence returns `SequenceConflict`; transaction interruption rolls back; independent writers cannot allocate duplicate sequences. |
| A07 | F08, N03, N05 | P1A | PRAGMA foreign_keys, WAL, synchronous and busy timeout readback; configured timeout boundaries; held writer gives `StorageBusy`; injected full-disk/I/O failure gives `StorageFailure`; recognizable corruption gives `StorageCorrupt`; no partial successful write. |
| A08 | N02, N04, N06, N07, N09, N10 | P1A | Run offline with network attempts denied/detected; no payload/secret canary in diagnostic logs; generated DB/WAL/test artifacts excluded from repository; report exact commands, versions, result counts and gaps. |
| B01 | F02, N07 | P1B | Exact typed record/source round trip, explicit categories/polarity/state, Unicode code-point spans, required nonempty sources, valid enum, record-text 65535/65536/65537 bytes and batch/source-count 0/1/100/101 boundaries; missing source `InvalidInput`, foreign source `ProjectMismatch`; rejected batch creates neither record nor FTS row. |
| B02 | F03, F08, N05 | P1B | Query/result boundaries, empty/punctuation query, quotes/operators treated literally, stable BM25/ID ordering and filtering before LIMIT; same query in another project cannot return foreign records. |
| B03 | F03, N03, N08 | P1B | Record/source/FTS changes atomic; reopen yields same candidates; query plan/fixtures enforce scoped eligibility; explicit-only schema 1-to-2 upgrade, unchanged source events, rejected implicit upgrades and failed-upgrade rollback. |
| B04 | F06 | P1B | Exact negation/numbers; explicit old-to-new replacement excludes old current record; cross-project replacement and attempts to replace an already replaced record fail; differing unsuperseded assertions both survive. |
| B05 | F06, N07 | P1B | Durable record eligible across revisions; revision-specific mismatch excluded by default; explicitly requested stale record labeled; missing current fingerprint never silently qualifies revision-specific record. |
| B06 | N02, N04, N06, N07, N09, N10 | P1B | Repeat offline/logging/repository hygiene checks for new paths, plus all P1A tests; report evidence and stop. |
| C01 | F04, F08, N05, N08 | P1C | Byte-identical serialization for repeat inputs; exact UTF-8 length including metadata; default 32768, overrides, invalid zero/boolean, multibyte and exact-fit boundaries. |
| C02 | F04, F06 | P1C | Mandatory IDs deduplicated and sorted; 50 distinct IDs accepted and 51 rejected; 100 raw references accepted and 101 rejected; missing/ineligible IDs fail explicitly; foreign ID `ProjectMismatch`; required bundle at B bytes passes B and fails B-1 with `RequiredContextOverflow`, no partial bundle. |
| C03 | F04, F06 | P1C | Optional records packed deterministically without text truncation; inherited ranking/caps/query validation; omissions and unresolved competing text visible; budgets too small for even empty envelope overflow. No automatic conflict detection claimed. |
| C04 | N02, N04, N06, N07, N09, N10 | P1C | Repeat common offline/hygiene/reporting tests and earlier suites; one snapshot across concurrent replacement, read-failure rollback, exact fresh-process reopen, no schema/content mutation for assembly; report evidence and stop. |
| D01 | F05, N03, N07, N08 | P1D | Checkpoint references same-project records and episode boundary; wrong owner/missing refs invalid; expected generation/sequence conflicts; schema 2-to-3 upgrade and rollback; state bytes 65535/65536/65537 and reference count 0/1/50/51 boundaries; oversize `BudgetExceeded`. |
| D02 | F05 | P1D | Fresh-process resume exact state and ordered later events; missing checkpoint `CheckpointMissing`, fingerprint mismatch `StaleCheckpoint`, unsupported checkpoint format `SchemaIncompatible`; no filesystem rollback claim. |
| D03 | F05, N03 | P1D | Kill process before BEGIN, during transaction, just before COMMIT, after COMMIT before response; reopen returns previous or fully committed generation as appropriate; retry with same checkpoint ID returns original or `IdempotencyConflict`. |
| D04 | F01..F06, F08 | P1D | Run full deterministic acceptance scenario in benchmark protocol with exact text, numeric revision, isolation, restart, and explicit overflow assertions. |
| D05 | N02, N04, N06, N07, N09, N10 | P1D | Rerun all passes offline; publish exact commands/results/changes/unresolved issues; stop. |

## Readiness evidence and remaining decisions

On 2026-11-16, a local standard-library probe observed Python 3.14.5, SQLite 3.53.4, successful in-memory FTS5 creation/insertion and literal MATCH. This is one capability observation, not support certification for all Python 3.12+ environments. That historical probe did not validate WAL, FK behavior or durability. The subsequent P1A report records local storage/rollback/concurrency tests; the P1B report now adds explicit migration and ranking/isolation tests. P1D adds observed process-recovery evidence; power-loss durability remains untested.

The initial resource defaults are finalized for implementation. Total database quotas and query cancellation are later design questions, not hidden Phase 1 guarantees. Research success floor tau, acceptable loss delta, pricing and experimental budgets remain research decisions, not blockers for P1A. Runtime evidence is limited to the tested environment and reported P1A/P1B/P1C/P1D behaviors; no agent task-success claim is made.

P1B authorization clarifies F02/F06: retain the original four record kinds and additionally support requirement/observation/hypothesis, explicit affirmed/negated/unknown polarity, active/provisional/superseded state, and defined optional source spans. Provisional/stale evidence is opt-in and labelled; superseded records never enter current retrieval. Validity intervals and automatic contradiction relations remain deferred. RecordStore and explicit upgrade_to_records preserve version-1 Store behavior; see [architecture](ARCHITECTURE.md) for detailed compatibility and copy-based upgrade procedures.

P1C uses only `current-v1`: active, durable/current-fingerprint records. Unknown polarity survives; stale/provisional/superseded pins fail explicitly. To represent a required conflict, the caller pins all required records, causing all-or-overflow behavior. No semantic detector or persisted conflict graph is added. Serialization format 1 includes explicit source spans, polarity, state, untrusted-data role and omission reasons; see [architecture](ARCHITECTURE.md). Retrieval is capped before removing mandatory duplicates; no hidden backfill or claim of complete recall. Tests C01–C04 cover these finalized contracts.

P1D finalizes F05 with CheckpointStore/schema 3 and explicit upgrade_to_checkpoints from canonical schema 2. No prior Store/RecordStore behavior changes. Checkpoints retain immutable generations and SHA-256-covered format-1 continuation state; state and event replay are bounded as above. Identical checkpoint IDs replay original fields before current expectations; changed fields conflict. Resume validates the latest generation in one read snapshot, never silently falls back, and uses a fixed replay boundary across explicit pages. See [architecture](ARCHITECTURE.md) for cursor limitations and typed error contracts. Required D01–D05 evidence is in [P1D_REPORT.md](P1D_REPORT.md).

Phase 2A implements a separate research harness, without changing minimum runtime contracts. Its workload/oracle/resource contracts and test traceability are in [P2A_BENCHMARK_SPEC.md](P2A_BENCHMARK_SPEC.md) and [P2A_REPORT.md](P2A_REPORT.md). This authorization excludes agents, model calls, retention algorithms, held-out evaluation and full campaigns. Earlier F09 research plans remain broader than this bounded harness phase.
