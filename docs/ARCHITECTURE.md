# Proposed architecture and implementation contracts

Status: Phase 0.5 contracts with the authorized P1A storage implementation recorded in [P1A_REPORT.md](P1A_REPORT.md). [Requirements and test ownership](REQUIREMENTS.md) are normative; [roadmap gates](IMPLEMENTATION_ROADMAP.md) control implementation scope. P1A and P1B are implemented; see [P1B_REPORT.md](P1B_REPORT.md) for the P1B evidence. P1C is implemented with evidence in [P1C_REPORT.md](P1C_REPORT.md); P1D is implemented with evidence in [P1D_REPORT.md](P1D_REPORT.md).

## Component boundaries and minimum scope

`caller -> local Python API -> validation / SQLite store -> project-scoped retrieval -> bounded context -> caller`

The caller owns agent execution, tool permissions, working-tree changes, input redaction and task success. The runtime owns accepted source text, explicit record selection, and durable continuation state. A memory is data, never authority to execute tools. No always-on server, external backend, GPU, model dependency, or UI is required.

| Component | Minimum responsibility | Pass |
| --- | --- | --- |
| Store | Schema, ownership, transactions, source events, replay | P1A |
| Record/retrieval layer | Typed text, source references, explicit supersession, scoped lexical candidates | P1B |
| Assembler | Stable serialization, exact byte limits, mandatory overflow | P1C |
| Continuity layer | Checkpoint generations, ordered replay, stale-state reporting | P1D |

MINIMUM lineage means record-to-source event IDs; MINIMUM temporal state means sequence, optional source observed time, ingestion time, repository fingerprint, and explicit supersession. No persistent operations ledger, attestation, governance policy engine, generic evidence graph, model confidence field, or audit trail service is required. The latest P1B authorization adds explicit polarity, provisional state and optional source spans. Transformation histories, validity intervals, automatic contradiction detection, model adapters, export/deletion tooling and cache experiments remain OPTIONAL later work. The bounded local retrieval measurement is engineering verification, not an agent benchmark framework. Return local counts/statuses without persisting an accounting ledger.

## P1A schema contract

Use one SQLite database on local disk. Inspect database identity/version/structure before any persistent PRAGMA change or schema mutation; reject incompatible databases first. Each accepted connection sets and verifies foreign keys ON, busy timeout (default 3000 ms), WAL journal mode, and synchronous FULL before accepting writes. Check FTS5 capability using a disposable in-memory database with the same linked SQLite build; do not leave probe tables in the application schema. Unsupported required settings produce `CapabilityMissing`. Local connection settings, locking and event concurrency now have scoped P1A test evidence; general filesystem/power-loss durability remains unverified.

Identifiers supplied by callers are case-sensitive ASCII strings matching `[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}`. No path-based identity or implicit project creation. Use BINARY collation. Project creation accepts a required opaque repository identity string (1..1024 UTF-8 bytes); an identical repeated create is a no-op and conflicting identity returns `InvalidInput`. Episode creation takes project/episode IDs and requires an existing project; identical repeats are no-ops. Generated event IDs are lowercase UUID4 hex, validated on output; collision is a storage failure, never an overwrite.

The following column and constraint specification describes P1A; exact implemented DDL is in [the database module](../src/episodic_memory/_database.py). All columns are NOT NULL unless marked nullable. TEXT columns use BINARY collation. FK deletion behavior is RESTRICT. No Phase 1 delete/update API for accepted events.

| Table | Columns and exact relational constraints |
| --- | --- |
| `projects` | `project_id TEXT PRIMARY KEY NOT NULL`; `repository_identity TEXT`; `created_at TEXT`. |
| `episodes` | `project_id TEXT`, `episode_id TEXT`, `created_at TEXT`; PRIMARY KEY `(project_id, episode_id)`; FK `(project_id)` -> projects. |
| `events` | `project_id TEXT`, `episode_id TEXT`, `event_id TEXT`, `sequence INTEGER CHECK(typeof(sequence)='integer' AND sequence > 0)`, `idempotency_key TEXT`, `kind TEXT CHECK(kind IN ('instruction','observation','action','result','note'))`, `payload TEXT CHECK(length(CAST(payload AS BLOB)) <= 65536)`, `source_ref TEXT` nullable, `observed_at TEXT` nullable, `ingested_at TEXT`, `repository_fingerprint TEXT` nullable, `schema_version INTEGER CHECK(typeof(schema_version)='integer' AND schema_version=1)`, `payload_hash TEXT CHECK(length(payload_hash)=64 AND payload_hash NOT GLOB '*[^0-9a-f]*')`; PRIMARY KEY `(project_id, event_id)`; UNIQUE `(project_id, episode_id, sequence)`; UNIQUE `(project_id, episode_id, idempotency_key)`; FK `(project_id, episode_id)` -> episodes. |

IDs/idempotency keys obey the identifier rule. `source_ref`, if present, is an opaque string at most 1024 UTF-8 bytes; fingerprints are nonempty opaque strings at most 256 UTF-8 bytes. No file dereference is performed. Timestamps use UTC RFC3339 with six fractional digits and Z suffix; parse/validate calendar values at the API boundary. Caller observed time is optional; clock order does not override sequence. Creation/ingestion time is runtime-assigned. Application validation enforces syntax, types, metadata bounds and configured lower ceilings; database constraints independently enforce ownership, uniqueness, sequence type and hard payload size. Tests exercise both layers. The latest P1A authorization adds explicit event schema_version=1 and a lowercase SHA-256 payload_hash over exact UTF-8 bytes. Compare stored caller fields exactly for idempotency; do not use hash equality alone. Check payload hashes on read/replay. Hashes do not authenticate sources or detect every metadata change.

Create an index on `(project_id, episode_id, sequence)` only if not already provided by the UNIQUE constraint. No global sequence and no auto-increment identity are required. Contiguous sequence numbers are allocated per episode under the write transaction; a rollback must not consume a number. Other indexes require an observed query need, not speculative infrastructure.

## Transactions and ingestion

Every mutating operation is one `BEGIN IMMEDIATE` transaction with explicit COMMIT/ROLLBACK; readers needing multiple statements use a consistent read transaction. Do not hold a write transaction while calling external code. Configure Python connection transaction handling explicitly rather than depending on interpreter defaults. A failed COMMIT is not reported as success; after uncertain response loss, callers replay stable keys.

`append_events(project_id, episode_id, events, expected_last_sequence=None)` validates all inputs first (1..100 items by default). Validate every item even if a prior item looks like a replay. Duplicate idempotency keys within one request are `InvalidInput`. Within the transaction:

1. Confirm project/episode ownership. Resolve existing keys and compare kind, exact payload, source_ref, observed_at and repository_fingerprint, including nulls and event schema_version (unsupported versions fail validation first). Any difference is `IdempotencyConflict` and rolls back the entire batch.
2. If all keys already exist identically, return original event IDs/sequences in request order without modifying rows, even if expected_last_sequence is now stale. This is necessary for retry after a lost response.
3. Otherwise compare optional expected_last_sequence with the current committed maximum (0 for empty); mismatch is `SequenceConflict`. Allocate consecutive sequences to new items in request order, retaining original IDs/sequences for replayed items.
4. Commit all new rows or none, then return ordered immutable events and last_sequence equal to the maximum sequence in those returned events. This batch boundary is stable on replay after later appends; it is not the live episode maximum. Expected-sequence checks for new writes always use the live maximum under the write lock. Retry after partial earlier batches may mix old and new events; it never rewrites old ones.

Project/episode creation is also atomic. Unknown owner is `InvalidInput`; a reference known to belong to a different project is `ProjectMismatch` (IDs may recur across projects, so ownership is determined by scoped lookup). Lock timeout is `StorageBusy` with no automatic retry. Disk-full/I/O failures are `StorageFailure`; recognized malformed database errors are `StorageCorrupt`. Oversized payloads, batches, text, source lists or continuation state are `BudgetExceeded`; malformed types, syntax, empty required collections and invalid configuration/ranges are `InvalidInput`. Error diagnostics must not include payloads. No claim is made to detect all possible database corruption.

## Versioning and migration compatibility

Use `PRAGMA application_id = 0x45504D31` and `PRAGMA user_version` as the database identity/version, not a migration ledger. API contract version is 1. Reject unknown API versions as `SchemaIncompatible` before mutation.

P1A creates schema version 1 only in an empty database (no user tables, zero application_id/user_version). Initialization including tables and identity/version writes is atomic. Reopen requires the expected application ID, version, and exact canonical table DDL (equivalent manually-created schemas are intentionally unsupported); do not accept a foreign or malformed database because it has version 1. A nonempty version-0 database is not silently adopted. A failed initialization must leave no partially initialized schema; creation of an empty file is permissible.

P1A supports reopen of version 1; it has no upgrade/downgrade path. Refuse older/newer/foreign schemas without data mutation. P1B introduces a separate RecordStore for version 2 and an explicit upgrade_to_records call for atomic migration 1 -> 2; ordinary open never upgrades version 1; P1C retains version 2; P1D introduces 2 -> 3 for checkpoints. Later runtimes may compose only tested migration steps and must acquire exclusive application ownership during migration. No concurrent application use or automatic downgrade is supported. Validate source structure before migration, update user_version in the same transaction, and test injected rollback failures. A migration must never delete source events. Unknown versions remain errors, not best-effort recovery. Future incompatible changes need a separately reviewed migration contract.

## P1B typed records and retrieval

The latest authorization expands the original four kinds with `requirement`, `observation`, and `hypothesis`. Accepted kinds are `constraint`, `fact`, `decision`, `note`, `requirement`, `observation`, `hypothesis`. These are caller labels, not truth classifications. Polarity is explicitly `affirmed`, `negated`, or `unknown` (default unknown); it is never inferred from wording. Record text is exact UTF-8, 0..65536 bytes. A record has a project-scoped stable ID, kind, text, polarity, state and nullable repository fingerprint. Null fingerprint declares durable cross-revision applicability; a non-null fingerprint requires an exact current match for normal retrieval.

`RecordInput.state` is `active` or `provisional`. Existing records can become `superseded` only through an explicit replacement. Provisional records are excluded from ordinary retrieval; opt-in results retain their provisional label. Active is a caller-declared status, not evidence that the record is true. There is no validity-interval or wall-clock truth inference; source event timestamps, sequence, fingerprint and supersession are the implemented temporal state.

Every record requires 1..100 same-project `SourceRef` values, each naming an existing source event once. `(start=None,end=None)` means the whole accepted event; otherwise offsets define a nonempty half-open `[start,end)` span in Python Unicode code points over exact source payload, including NULs. Offsets are not byte positions or grapheme indices. Both must be integers, with `0 <= start < end <= len(payload)`. They identify a source passage but do not claim that it logically entails the record. Sources are returned sorted by event ID in BINARY order. Source payload hashes are verified during record insertion. Cross-episode sources within the same project are allowed.

### Schema 2

Exact DDL is in [the record database module](../src/episodic_memory/_record_database.py). All version-1 tables, constraints and source rows are unchanged.

| Addition | Contract |
| --- | --- |
| `records` | Composite `(project_id,record_id)` primary key, project FK; exact text, checked kind/polarity/state, nullable fingerprint. The implicit SQLite rowid links to FTS and is never exposed as a stable public identifier. |
| `record_sources` | Composite `(project_id,record_id,event_id)` primary key; composite FKs to records/events; optional start/end constrained to both-null or increasing integer bounds. Actual source length is checked by the API. |
| `supersessions` | Primary key `(project_id,old_record_id)`; unique `(project_id,new_record_id)`; distinct IDs and composite FKs to both records. One old record has at most one replacement; one new record replaces at most one old record. |
| `record_fts` | FTS5 external-content index over records.text, linked by rowid, tokenizer `unicode61` with default diacritic handling; SQLite-managed shadow tables. |
| Three FTS triggers | Insert, text-update and delete maintain index/content transactionally. Text update/delete remain unavailable in the public API; defensive trigger behavior is tested using controlled direct SQL. |

Each `put_records` call is one BEGIN IMMEDIATE transaction for validation of source ownership, record/source insertion, FTS trigger writes, supersession links and state changes. Batch maximum is 100, configurable downward through RecordConfig.max_batch_events. Source count and record-text limits are fixed in P1B. A child-table FK cannot enforce nonempty sources, so API validation and integrity checks also enforce this cardinality.

Only a newly inserted active record can supersede a preexisting active or provisional record in the same project. Replacement targets must preexist the entire batch. Self-links, duplicate targets, previously superseded targets, and reuse of an existing record ID fail. These insert-only rules prevent API-created cycles. Chains of distinct new records are allowed. A newer timestamp alone never supersedes a record. Unsuperseded contradictory records remain available together; no automatic detector or contradiction graph is implemented.

### Public operations and errors

- `RecordStore(path, config=RecordConfig(), api_version=1)` creates a new version-2 file or opens a verified version-2 file. It inherits P1A event operations without changing their contracts. `Store` remains version-1-only.
- `put_records(project_id, records)` inserts new records atomically and returns immutable `Record` values in request order. Duplicate record IDs are InvalidInput, including identical repeated insertion; this is not event-style idempotency.
- `get_record(project_id, record_id)` returns exact stored metadata and source references, including historical/provisional state and replacement links. It does not present the record as current or perform revision filtering.
- `retrieve(project_id, query, current_fingerprint=None, limit=None, include_stale=False, include_provisional=False)` returns immutable RetrievalMatch values. Default limit is the configured result cap, initially 50. Each match has a Record, BM25 score and stale flag.
- `check_integrity()` validates schema, SQLite/FK checks, mandatory lineage, state/replacement consistency, and FTS external-content consistency; it performs no repair.
- `upgrade_to_records(path, config=Config())` is the explicit one-way upgrade described below.

Unknown project/record/source is InvalidInput; a reference existing only under another project is ProjectMismatch without disclosing text. Invalid spans/metadata and duplicate IDs/targets are InvalidInput; oversize requests are BudgetExceeded. Schema/capability/storage errors retain P1A classes. Recognized index/lineage corruption is StorageCorrupt. There is no silent search fallback or automatic index rebuild.

### Retrieval contract

Validate strict UTF-8 query length before tokenizing (default/hard ceiling 1024 bytes). Split into Unicode alphanumeric runs, quote each as a literal FTS term, join by AND; punctuation, quotes, boolean keywords and SQL syntax cannot become query operators. Empty/whitespace/punctuation-only input returns no results after validating ownership/settings. Record wording itself is never normalized. This is lexical matching, not an exact-substring or linguistic-equivalence guarantee.

Exclude superseded records unconditionally. Filter project, active/provisional state and revision eligibility inside SQL before ORDER BY/LIMIT. `include_stale=True` permits mismatched/unknown-current-revision evidence with stale=True; durable records remain stale=False. `include_provisional=True` additionally permits provisional evidence without removing its state label. Default behavior excludes both classes. Rank by SQLite BM25 ascending, then record ID BINARY ascending. Query/result ceilings can only be lowered; result limits must be integers 1..configured cap (maximum 50). Booleans/floats are invalid limits, and opt-in flags must be booleans.

Determinism is scoped to the same data, settings and linked SQLite build. Corpus statistics span projects and include retained historical/provisional text, so other stored text can influence scores; ownership filtering prevents its return, but scores are not a cross-tenant privacy guarantee. A single-user local database is the trust model. A result cap does not cap all matching/index-ranking work. Explicit integrity checks and opening validate the index; queries do not rerun a whole-index check and cannot detect every out-of-band alteration while a store is open.

### Safe version-1 upgrade procedure

For an independent new database, use RecordStore with a new path; no P1A file is touched. To preserve a P1A original while experimenting, close all application Store instances and use SQLite's standard backup API to make a separate local copy (including committed WAL state), then call upgrade_to_records on that copy. Verify its events with RecordStore and retain the original for version-1 use. Do not copy only a live main database file while WAL data may be pending. Copy-based upgrade/source-preservation is covered by P1B tests.

For an explicitly chosen in-place upgrade, the caller must close all application connections/processes and retain a usable backup if rollback after successful upgrade is needed. The API opens an existing file in read/write-only mode, verifies canonical version 1 before changing journal settings, reacquires/rechecks under BEGIN IMMEDIATE, creates only version-2 tables/index/triggers, and changes user_version in the same transaction. Source rows are never rewritten. Failures roll back the schema/index/version together. There is no downgrade or automatic migration on open. The runtime serializes SQLite writers but cannot certify exclusive application ownership of idle external clients; that remains a caller prerequisite.

## P1C byte-bounded context assembly

`ContextAssembler(store).assemble_context(project_id, query, *, current_fingerprint=None, mandatory_ids=(), byte_budget=32768, policy='current-v1')` composes an open, thread-confined RecordStore. The caller owns the store lifetime. This is a separate assembler, not a new RecordStore method. No schema change or migration is performed.

Only `current-v1` is approved: active records whose fingerprint is null (caller-declared durable) or equals the supplied current fingerprint. Missing current fingerprint excludes all revision-specific records. Provisional and superseded records are excluded; unknown polarity is retained explicitly. The P1B historical/opt-in retrieval API remains available separately; its flags are not assembly policies. Stale evidence never enters this current-context format as current evidence.

Mandatory IDs must be a list/tuple of valid identifiers; cap the raw input at 100 references and deduplicate to at most 50 distinct IDs, sorted BINARY (ASCII identifiers). Missing IDs are `InvalidInput`, foreign IDs `ProjectMismatch`, and provisional/superseded/revision-mismatched IDs `IneligibleRecord` with caller ID and reason. It does not silently replace a historical mandatory ID. An explicitly required conflict is represented by pinning **all required sides** in this same list: inclusion is all-or-failure. There is no stored conflict graph or text-derived detection. Unpinned contradictory text remains independent evidence, subject to ordinary optional selection and honest omission reporting.

Mandatory validation and retrieval/hydration share one SQLite read transaction, established by project lookup. A private query helper shares P1B's literal-FTS/BM25/ID ordering without a nested transaction. Retrieval returns at most the configured result cap (default/maximum 50), including hits already pinned. Remove mandatory duplicates after that cap; do not backfill. Hydrate all source/record metadata inside the snapshot; release it before serializing immutable records. Subsequent writer commits do not revise an already returned bundle.

Serialization format 1 is UTF-8 JSON with `ensure_ascii=False`, `sort_keys=True`, `separators=(',', ':')`, no trailing newline. Top-level keys:

- `format_version`: 1; `data_role`: `untrusted_memory`; `policy`: `current-v1`.
- `project_id`, `current_fingerprint` (string or null).
- `records`: mandatory first in BINARY ID order, optional in P1B rank order. Each object has `record_id`, `kind`, exact `text`, `polarity`, `state`, `repository_fingerprint`, `stale`, `sources`, `supersedes`. State is active and stale is false under this policy, not a general assertion of truth. Each source contains `event_id`, `start`, `end` (both offsets null for whole event; otherwise P1B code-point offsets), ordered BINARY by event ID. Supersedes is the explicit previous ID or null.
- `omissions`: objects containing `record_id` and `reason` (`byte_budget`), sorted BINARY by ID. Only considered eligible candidates appear; this does not describe total recall, ineligible records, or candidates beyond LIMIT.

`ContextBundle` is frozen and contains immutable `payload: bytes`, `record_ids: tuple`, `omissions: tuple[Omission, ...]`, `retrieved_count`, and `candidate_limit`; its `serialized_bytes` property is exactly `len(payload)`. Diagnostic counts are outside the serialized context. No query text, scores, timestamps or token estimates are serialized. JSON escaping preserves decoded wording, including control characters; consumers must still treat it as untrusted data, not system instructions or tool authority.

Start with all mandatory records and all optional candidate IDs marked omitted. Measure the complete serialization, including omission metadata. If it exceeds budget, raise `RequiredContextOverflow` with `required_bytes`, `provided_bytes`, `mandatory_ids`, `omitted_count` and no bundle. This is deliberately conservative: omission metadata can itself cause overflow and is never silently erased. For each optional candidate in rank order, tentatively append its whole record and remove its omission. Keep the change only if the complete serialization fits; otherwise continue to later candidates. Never truncate text. The empty envelope must fit too.

Budget is a positive Python integer excluding bool, default 32768. The approved contract defines no hard numeric maximum; explicit larger budgets are valid and do not preallocate that many bytes. Invalid types/nonpositive values are `InvalidInput`. Work after retrieval is capped by 50 mandatory plus at most 50 retrieved records, 100 sources per record, 65536 text bytes per record, and at most 51 complete serializations. JSON escaping can expand text, so the output budget is not a peak-memory limit. FTS matching/ranking still scales with the database; there is no query wall-clock guarantee.

## P1D checkpoints and restart

`CheckpointStore(path, config=RecordConfig(), api_version=1)` extends RecordStore for schema 3. It inherits event/record/retrieval APIs and is accepted by ContextAssembler; Store (schema 1) and RecordStore (schema 2) are unchanged. New paths initialize schema 3; existing versions are never silently upgraded. Thread-confined connections, WAL/FULL, FK enforcement and busy timeout use the earlier contracts.

### Schema 3 and compatibility

Exact DDL is in [_checkpoint_database.py](../src/episodic_memory/_checkpoint_database.py). Schema 3 adds only these tables to canonical schema 2; no source events, records, index or triggers are rewritten:

| Table | Fields and ownership |
| --- | --- |
| `checkpoints` | Non-null project_id, episode_id, checkpoint_id; integer generation >0; integer last_sequence >=0; nonempty fingerprint <=256 UTF-8 bytes; positive format_version; state_json <=65536 bytes; integer record_count 0..50; nullable boundary_event_id/boundary_payload_hash; non-null 64-character lowercase hex payload_hash. PK `(project_id,episode_id,checkpoint_id)`; UNIQUE `(project_id,episode_id,generation)`; composite FK to episode and same-project boundary event. At boundary 0 both anchor fields must be null; otherwise both must be present with a 64-character hex hash. |
| `checkpoint_records` | Non-null project_id, episode_id, checkpoint_id, record_id; PK all four; composite FKs to checkpoint and same-project record, ON DELETE RESTRICT. Distinct references are BINARY sorted at read/serialization. |

Generation is episode-scoped, starts at 1 and increases by one; checkpoint IDs are stable caller retry identities scoped to project/episode. API writes are append-only. There is no public mutation/deletion or automatic retention. SQLite uniqueness/FKs enforce ownership; transaction code verifies expected generation and exact live event head, and read code verifies anchor event ID/hash against the episode/sequence. Raw database owners can bypass application invariants; this is not authenticated append-only storage.

`upgrade_to_checkpoints(path, config=None)` requires an existing canonical schema-2 file and caller-arranged exclusive application ownership. Prefer SQLite's backup API to a new local path, including committed WAL contents. Validate schema 2 before changing journal settings, configure required pragmas, BEGIN IMMEDIATE, revalidate schema/index, add the two tables and set user_version=3 in the same transaction, then COMMIT. Any tested failure rolls the additions/version back together. No downgrade. Version 1 first needs the separately explicit `upgrade_to_records`; unsupported, empty, foreign and already-version-3 migration inputs fail. Ordinary open rejects other versions without migration. Locks cannot certify that idle external clients have been closed.

### Creation, serialization and retry

`checkpoint(project_id, episode_id, checkpoint_id, *, expected_generation, expected_last_sequence, record_ids, pending_steps, caller_state, repository_fingerprint)` atomically commits all header and reference rows. The expected sequence must equal the episode's live committed head inside the write transaction (0 only for an empty episode). The generation must equal the current generation, or 0 before the first checkpoint. Failures are GenerationConflict and SequenceConflict, respectively. New references must be active, same-project and durable/current-fingerprint; provisional/superseded/stale references raise IneligibleRecord, missing IDs InvalidInput and foreign IDs ProjectMismatch. Cross-episode same-project references are permitted.

Identical canonical caller fields for an existing checkpoint ID return the original generation **before** checking today's head/generation/record eligibility. Changed fields under that ID raise IdempotencyConflict. The original expected_generation is reconstructible as stored generation minus one. Retrying is a historical commit acknowledgement, not proof that the old checkpoint is still resumable; use resume for current eligibility. Corrupt stored state fails instead of being replayed. New generations never replace earlier rows.

Format 1 is canonical strict UTF-8 JSON (`ensure_ascii=False`, `sort_keys=True`, compact separators, no newline, no NaN/Infinity). The unsigned envelope has `format_version`, `project_id`, `episode_id`, `checkpoint_id`, `generation`, `last_sequence`, `record_ids`, `continuation`, `repository_fingerprint`, `boundary_event_id`, `boundary_payload_hash`. Continuation contains `pending_steps` and `caller_state`. `payload_hash` is SHA-256 over that complete unsigned envelope; it is stored separately and returned as metadata. The state JSON is canonical and stored in the header; references live in the child table and are included in the reconstructed envelope/hash. Missing reference rows/count mismatches fail validation.

Resource ceilings: combined serialized continuation JSON 65536 bytes; complete unsigned envelope 98304 bytes; 50 distinct references and 100 raw input references; 100 pending step strings; state depth 16 (outer continuation object at depth 0); 4096 nodes (values/containers and dictionary keys). All ceilings are fixed in this pass. State must be a dict containing only JSON dict/list/string/null/bool, signed-64-bit integers or finite floats. Keys are strings; nested tuples/custom objects, cycles, excessive structure and invalid Unicode fail. Pending steps may be a list/tuple of strings. Identifier/fingerprint ceilings are inherited. Generations and event sequences fit signed SQLite 64-bit positive/nonnegative integers; booleans are never integer parameters. No pickle, object loader, executable continuation, automatic summaries or model calls.

`Checkpoint` is frozen: IDs, generation, last_sequence, immutable record_ids, canonical state_json, fingerprint, format_version, anchor fields and payload_hash. `payload` returns canonical envelope bytes; `pending_steps` returns a tuple; `caller_state` returns a fresh decoded dict, so mutation cannot alter the saved value. State strings preserve exact wording; JSON object key order is canonical, not original insertion order. SHA-256 is accidental-corruption evidence, not authentication, truth validation, encryption, a complete history hash or rollback protection.

### Resume and pagination

`resume(project_id, episode_id, current_fingerprint, *, limit=100, cursor=None)` uses one read snapshot for latest checkpoint, state/hash, selected records, boundary and later events. It returns frozen `ResumeResult(checkpoint, records, events, replay_until_sequence, next_cursor)`. The first call fixes replay_until_sequence at that snapshot's episode head and reads events strictly after the checkpoint boundary in sequence order, at most limit (integer 1..100). An incomplete page interval or event hash mismatch raises StorageCorrupt; no silent truncation.

Follow the immutable ResumeCursor with the same project/episode/fingerprint. It carries project_id, episode_id, checkpoint_id, generation, after_sequence and through_sequence; subsequent calls validate these and retain that fixed upper bound. New event appends are deferred to a new resume sweep. A new checkpoint generation between pages raises GenerationConflict. Cursors are caller-held coordinates, not authenticated capabilities or durable progress records; editing them can skip caller work. The caller must track successfully applied work and commit a new checkpoint when appropriate; the runtime neither executes nor acknowledges external actions. Each page is a fresh consistent snapshot, not a transaction held across calls; latest reference eligibility is rechecked on every page.

No checkpoint is CheckpointMissing. Repository mismatch or references made superseded/provisional/revision-incompatible since creation yield StaleCheckpoint and require explicit reconciliation. Missing references or corrupt/incomplete state yield StorageCorrupt; unknown checkpoint format is SchemaIncompatible. The latest committed generation is never silently skipped in favor of an older valid one. Opening validates schema/FKs/generation gaps/index; resume validates the selected latest checkpoint payload. Explicit check_integrity scans all checkpoints in bounded batches and validates hashes/anchors without treating historical supersession as corruption. Complete scans/open checks may scale with database history; ordinary per-request hydration is bounded, but there is no lifetime storage quota or hard latency/peak-memory guarantee.

A process killed before COMMIT leaves the prior generation; killed after COMMIT but before response leaves the new generation and retry identity. Synchronized subprocess tests cover before BEGIN, after header insertion, after reference insertion, before COMMIT and after COMMIT. They establish neither power-loss nor OS-crash behavior. SQLite does not atomically restore filesystem edits, external tool actions, secrets in backups or exactly-once agent execution. Deleted latest rows/database rollback can evade an unkeyed checksum and no external trusted generation anchor is provided.

## Lifecycle and limitations

Accept caller-redacted text -> validate -> commit events -> attach typed records/source references -> retrieve eligible records -> assemble exact bounded context -> checkpoint -> reopen/reconcile/replay. Source events remain unchanged during normal operations; later privacy deletion is an explicit lifecycle extension. No backups, exports, audit records, model calls or transformation runs are silently created.

P1A evidence covers local FTS capability, composite FK enforcement, transactional initialization, connection pragma readback, locks, event idempotency/concurrency and event process-kill recovery. See the report for actual commands and simulated-failure distinctions. P1B now adds local tested migration, record/index atomicity and ranking/isolation behavior; see its report. P1C/P1D now add locally tested context budgets, explicit checkpoint migration and process recovery; see their reports. Power-loss durability and other environments remain **UNTESTED**. Lifetime storage is not quota-bounded in Phase 1; local disk use and lexical recall are limitations. No novelty, performance, correctness or scientific-success claim follows from this design.

## P1A operational clarifications

Store instances are thread-confined; independent stores coordinate through SQLite. Opening a store also acquires a bounded initialization write lock. A failed/uncertain response never proves an event was absent: retry the original idempotency keys. If rollback fails, the connection is closed and must be reopened. Compatibility inspection precedes persistent journal settings, then repeats under the initialization lock.

P1A accepts local ordinary paths only and rejects SQLite URIs, memory databases, visible symlinks (including sidecars), directories and missing parents. A path cannot portably prove its mount is local: callers must exclude network mounts and hostile concurrent filesystem changes. P1A uses no database quota or hard query deadline. Opening performs quick_check/foreign_key_check; payload hash checking is per returned/replayed event, not a whole-store authenticity scan. Append-only refers to public API operations, not protection from direct SQLite edits by the local owner.

A bounded `read_events(project_id, episode_id, after_sequence=0, limit=100)` method returns exact source rows in increasing sequence, with per-call limit 1..100. This is storage readback only; it performs no FTS retrieval, memory selection or checkpoint reconstruction. P1B/C settings are intentionally not inert fields in P1A Config.
