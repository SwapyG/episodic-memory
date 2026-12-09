# P4G — bounded memory inventory and exact-ID inspection

2026-12-02, Australia/Perth. **PASS within the documented read-only and pagination scope. P4E recommendation 2 is satisfied.** Two additive MCP tools discover record metadata without text search and inspect a known ID, including historical records. All **393 unchanged P4F tests plus 23 new tests pass: 416 total**, with zero failures, errors, skips or network audit attempts. Discovery and inspection do not establish relevance, semantic freshness, factual truth or justified reliance.

This phase authorizes one reviewed local commit only. No push, release, private-alpha launch, live experiment, project reset or automatic next phase.

## Actual baseline and changed paths

Clean starting branch: `research/episodic-memory-p2e`. Actual HEAD and reviewed P4F completion commit: **`66358679bf02e90e22a6f5ea201481cfc80ec33b`**, `fix(adapter): expose memory freshness verification scope`. The baseline was not the earlier P4E documentation commit. Initial inventory covered 161 tracked files, ignored configuration/database and historical local evidence; Git reported no tracked or untracked changes. The baseline suite passed **393 tests in 23.325 s**, with zero failures/errors/skips/network audit attempts.

Read AGENTS, README, [P4E](P4E_MEMORY_USABILITY_GATE.md), [P4F](P4F_MEMORY_FRESHNESS.md), the [P3A interface](P3A_WORKING_INTEGRATION.md), relevant prior reports and frozen contracts, and actual schema, record, context, checkpoint, adapter, transport and test code. P4F is retained, P4C remains closed and P4D remains completed. Python 3.14.5, SQLite 3.53.4 with working FTS5, macOS 27.0.1 arm64 were observed; no new portability claim is made.

Exactly five versioned paths change:

| Path                                                    | Change                                                                                                                           |
| ------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| [Adapter](../src/episodic_memory_codex/__init__.py)     | Register/dispatch the two read-only tools; select the read-only view; apply their total response budgets through existing guards |
| [Read view](../src/episodic_memory_codex/inspection.py) | Adapter-local schema-3 reader, bounded keyset inventory, cursor validation and exact record/provenance inspection                |
| [Regression tests](../tests/test_codex_inspection.py)   | 23 new disposable-store and public STDIO tests                                                                                   |
| [README](../README.md)                                  | Current status, usage and limitations                                                                                            |
| This report                                             | Contract, design, evidence and stopping decision                                                                                 |

No existing test, core runtime file, database schema/index, transport implementation, registration or historical report was modified. No original record, source event, supersession or administrative checkpoint was added. The phase's explicit preservation requirement overrides generic task-end checkpoint guidance.

## Problem and design decision

The current FTS5 implementation indexes record text only. Record IDs and source labels need not appear in that text, an empty query remains empty, and known-ID history retrieval presupposes knowing the ID. P4E identified this usability gap; no ranking defect or need for semantic search is inferred.

The preimplementation design was recorded locally in `design-before-implementation.md`, before the new tests and source changes. It separates discovery, inspection and relevance search. Existing P3A documentation describes its original five tools; it does not freeze a maximum tool count. Existing discovery tests consume the registered `TOOLS` set. The two new tools are additive; the original five tool schemas and their response meanings remain intact. P1C context bytes, P1D checkpoint formats and historical research contracts remain frozen. No migration was necessary or performed.

Inventory uses the existing `(project_id, record_id)` primary-key index and a bounded ID range. There is no state-leading index, so filling a filtered page by scanning until 50 matching records could traverse an arbitrarily large sparse range. Instead, each page examines at most `limit` records plus one lookahead, filters the first `limit` in memory, and returns an explicit continuation. This can produce an empty filtered page with more work remaining. No OFFSET, total count, body scan, ranking or new index is introduced.

Exact inspection reuses the core's ownership lookup, record validation and one-hop supersession loaders inside a single read transaction. It exposes source labels alongside source IDs without fetching source-event payloads or opening labels. An internal read-only subclass avoids the ordinary writable constructor's initialization and FTS integrity-write path. This uses pinned private core helpers intentionally: it is adapter implementation coupling, not a new supported core API. Future core/schema changes require compatibility review.

Rejected alternatives include interpreting empty search as inventory, indexing IDs/source labels into FTS, automatically broadening queries, adding a lifecycle index/migration, scanning indefinitely to fill filtered pages, retaining transactions across calls, signing cursors with a new secret, and traversing whole lineage chains. These either change existing semantics, require unnecessary infrastructure, or exceed this bounded scope.

## Public input contract

Both tools are registered with `readOnlyHint=true`, take JSON objects and reject additional properties. No argument chooses a project, database path or source to fetch. The selected project remains the adapter's hash-derived namespace and project-local database. Input validation is enforced by the adapter, not merely advertised in discovery.

| Tool / field               | Type and limits                                                                         | Default / meaning                                                                  |
| -------------------------- | --------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `memory_inventory.state`   | `all`, `active`, `provisional`, or `superseded`                                         | `all`; exact lifecycle selection, not truth or revision eligibility                |
| `memory_inventory.limit`   | Exact integer 1–50; booleans rejected                                                   | 50; number of candidate records examined before filtering, excluding one lookahead |
| `memory_inventory.order`   | Only `record_id_asc`                                                                    | Binary ascending record-ID order                                                   |
| `memory_inventory.cursor`  | Canonical JSON **string**, at most 1,024 UTF-8 bytes                                    | Omit initially; explicit null is invalid                                           |
| `memory_inspect.record_id` | Required native ASCII identifier, 1–128 characters, `[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}` | Exact lookup; no query parsing or prefix matching                                  |
| Both `.byte_budget`        | Exact integer 1,024–131,072; booleans rejected                                          | 131,072; entire serialized tool-data response, including P4F scope                 |

Inspection intentionally accepts the native 128-character ID ceiling so every inventory ID can be inspected. Existing MCP write/history-ID limits remain 80 bytes. `byte_budget` is a maximum, not a promise that a requested record fits. Smaller budgets can yield `BudgetExceeded`.

## Public output contract

Both responses retain `data_role=untrusted_historical_data`, the scoped `project_id` and P4F `verification_scope`. The two new representations have `format_version=1`; this does not change any core serialization version.

Inventory additionally returns exactly:

| Field                     | Meaning                                                                                                              |
| ------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| `state`, `order`, `limit` | Effective selection parameters                                                                                       |
| `scanned_count`           | Candidate records in this page's window, at most `limit`, excluding lookahead                                        |
| `records`                 | Zero to 50 metadata objects, each containing only `record_id`, `kind`, `polarity`, `state`, `repository_fingerprint` |
| `next_cursor`             | Continuation string, or null when this page's range is exhausted                                                     |
| `exhausted`               | Boolean: no later candidate record was visible in this page's snapshot                                               |
| `consistency`             | Fixed `per_page_snapshot_not_cross_page`                                                                             |

No record body, source payload, recursive lineage or total inventory count is returned by inventory. Metadata itself can be sensitive and is checked by the existing response guard.

Inspection additionally returns `inspection_role=historical_inspection` and `record`. The latter contains the native record fields: `project_id`, `record_id`, `kind`, `text`, `polarity`, `state`, `repository_fingerprint`, `sources` (event ID and optional start/end offsets), `supersedes` and `superseded_by`. It also contains:

- `provenance.event_ids`: the existing ordered source IDs.
- `provenance.source_ref`: the original adapter convention's primary label, where a referenced first event belongs to `record:<record_id>`; otherwise null.
- `source_labels`: ordered `{event_id, source_ref}` pairs for all referenced events, including native records. Each label is nullable or at most 1,024 UTF-8 bytes; at most 100 sources are supported.

The body and original assertions are returned unchanged, subject to existing sensitivity and size rejection. Inspection returns only direct predecessor/successor IDs, not their bodies or recursive descendants. A source label is an opaque caller-supplied reference, not verified provenance or permission to open a URL/file. Event payload authentication is not newly claimed by returning its label.

## Cursor, snapshot and concurrent-change semantics

Each cursor is a canonical, compact, sorted-key JSON string with exactly `format_version=1`, `project_id`, `state`, `order=record_id_asc`, and `after_id`. It is UTF-8 bounded and parsed as data. Wrong types, unsupported versions, malformed/noncanonical JSON, duplicate keys, invalid IDs and incompatible filter/order are rejected with existing typed errors. Cross-project cursors raise `ProjectMismatch`; a missing scoped boundary raises `InvalidInput`. SQL values are parameterized; cursor contents never become executable SQL.

The boundary is the last **examined** record, even if the lifecycle filter omitted it. Continuation validates that the ID still exists in the project, but does not require it to retain the old lifecycle state. Changing `limit` or `byte_budget` is permitted; changing the filter/order is not. The boundary ID may therefore disclose a nonmatching lifecycle record ID within the same authorized project. Lifecycle filtering is selection, not a separate access-control boundary.

Cursors are unsigned positions, not credentials or proof that a preceding page was read. A caller can edit one to another valid same-project boundary and deliberately skip records; the test suite demonstrates this rather than claiming tamper authentication. No cursor grants foreign-project access or bypasses parameter validation.

Inventory's ownership check, boundary check and indexed range read share one SQLite read transaction. Exact inspection's record, sources and lineage likewise share one read transaction. Across separate calls there is **no retained snapshot, mutation token or authenticated completeness proof**:

- With unchanged valid data, following returned cursors yields all matching records once in binary ID order.
- Inserts before the cursor are not revisited; later inserts may appear on subsequent pages.
- Supersession can change the state of an already-returned record. Later pages use their own current snapshot, including newly created successors after the boundary.
- An earlier `exhausted=true` does not imply no future insertions. Empty filtered pages can have `exhausted=false` and a non-null cursor.
- After changes, restart inventory and review consequential conclusions. Repeated scans during ongoing writes still do not constitute a cross-page snapshot guarantee.

## Read-only, privacy and P4F boundaries

The new view opens SQLite with URI **`mode=ro`** and **`PRAGMA query_only=ON`**, preserves the 3,000 ms busy timeout and reuses existing path/symlink/hardlink/64 MiB main-file admission checks. Tests verify writes fail even after disabling `query_only`, because the URI connection remains read-only. Missing databases are not created; initialized schema 3 is required, and older/pristine schemas are rejected without migration. No FTS integrity-write command, source event, record update, supersession or checkpoint is issued by either operation. SQLite may manage connection/sidecar state; logical data preservation does not imply bit-identical WAL/SHM files.

The schema-3 validator still checks exact DDL, quick integrity, foreign keys and checkpoint generation structure. These admission checks can traverse the database. The new connection therefore applies a cumulative progress-callback work allowance, nominally **5,000,000 SQLite VM instructions**, with callbacks every 1,000 instructions. Exhaustion becomes payload-free `BudgetExceeded`, including initialization or a later read. This is a coarse SQLite progress quota, not exact CPU accounting, a wall-time deadline or a bound on OS I/O stalls. It does not charge the fixed in-memory FTS/schema capability probes. The existing main-file size ceiling is not a WAL quota or process-memory guarantee. Large valid stores can be refused when validation exceeds the allowance; there is no unbounded fallback.

Native lookup of a missing ID can check other projects to preserve the existing `ProjectMismatch` versus `InvalidInput` convention. That secondary lookup lacks a record-ID-leading index and may scan, subject to the same work quota. No foreign body, source label or lifecycle metadata is returned. The differing error classes preserve an existing existence signal; this phase does not claim stronger indistinguishability or protect against someone who already has raw filesystem access.

The shared `reject_sensitive` check and serialized response cap run before returning results. Recognized sensitive native text, labels or metadata fail closed with payload-free errors. The existing detector is not exhaustive secret detection; inventory does not examine omitted bodies. Sensitive metadata can make a page fail rather than return a partially filtered/redacted result. No silent truncation is performed. A large valid native record with 100 source labels can exceed the total cap and be uninspectable through this bounded interface; no export fallback was added.

Both new tools **do not observe Git HEAD**. They use the unchanged P4F scope with `observed_repository_fingerprint=null`, per-record `revision_compatibility=unverified`, and semantic freshness/factual truth both unverified. This remains true for a stored fingerprint that happens to match the repository. Inventory uses scope section `inventory`; inspection uses section `record`. The lifecycle state is copied from the returned snapshot. Presence, exact lookup, active state and stored fingerprint do not establish current truth. Review current sources before reliance. Active-retrieval eligibility and checkpoint rejection remain unchanged elsewhere.

## Observed disposable public workflow and resource measurements

The isolated workflow created **56 synthetic records**, including active, provisional and superseded states, and one fixture checkpoint before the read-only sequence. A fresh STDIO process discovered 50 metadata rows, continued to the remaining six, and inspected `decision-v1`, `decision-v2` and provisional `r000`. It verified the original Unicode source label, old text, direct lineage and unverified scope. Before/after ordinary search responses were identical. The entire logical database dump and fixture configuration were unchanged across discovery/inspection; no writes occurred in that sequence.

The following are individual local STDIO round trips, measured with `perf_counter_ns`, not estimates of general performance or a model campaign:

| Operation                        | Returned records | Tool-data UTF-8 bytes | P4F scope increment | Cursor bytes | Elapsed ms |
| -------------------------------- | ---------------- | --------------------: | ------------------: | -----------: | ---------: |
| First inventory page             | 50 metadata      |                10,810 |               4,777 |          162 |     10.589 |
| Second inventory page            | 6 metadata       |                 1,920 |                 950 |     0 (null) |      1.098 |
| Inspect superseded `decision-v1` | 1 body           |                 1,310 |                 528 |            — |      0.956 |
| Inspect active `decision-v2`     | 1 body           |                 1,302 |                 524 |            — |      0.879 |
| Inspect provisional `r000`       | 1 body           |                 1,255 |                 522 |            — |      0.858 |

Counts use the adapter's canonical UTF-8 encoding; the outer JSON-RPC/content wrapper is additional. Scope increment is the difference with that outer tool-data field removed, including its key and punctuation. The first measured call includes cold-path work; cache/startup effects were not separately measured. No token, inference, formation-cost saving, economic benefit, representative latency distribution or large-scale result is inferred.

The actual query plan was:

```text
SEARCH records USING INDEX sqlite_autoindex_records_1 (project_id=? AND record_id>?)
```

`PRAGMA index_list('records')` showed that existing primary-key index; no temporary sorting B-tree or schema addition was required. Page extraction fetches at most 51 candidate rows. Global schema validation and the missing-ID convention have the separate scan implications described above; the indexed page plan does not prove constant total call cost.

Representative inventory excerpt (envelope and remaining rows omitted):

```json
{
  "state": "all",
  "order": "record_id_asc",
  "limit": 50,
  "scanned_count": 50,
  "records": [
    {
      "record_id": "decision-v1",
      "kind": "requirement",
      "polarity": "unknown",
      "state": "superseded",
      "repository_fingerprint": null
    }
  ],
  "exhausted": false,
  "consistency": "per_page_snapshot_not_cross_page"
}
```

The actual `next_cursor` must be copied unchanged from the full response, with the same state/order. Inspection of `decision-v1` returned `Do not exceed 10 ms.`, `superseded_by=decision-v2`, and opaque label `synthetic:requirement-A:界`; `decision-v2` retained the explicit 20 ms replacement. Neither assertion was promoted or certified true. These are synthetic software fixtures, not new research episodes.

## Acceptance traceability

All methods below belong to `InspectionTests` in [test_codex_inspection.py](../tests/test_codex_inspection.py). Existing tests were neither changed nor weakened.

| Category                            | New test methods / observed coverage                                                                                                                                                                                                                                                                                                                  |
| ----------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| A: empty                            | `test_empty_inventory_is_explicit_exhausted_and_read_only`; empty rows, null continuation, no logical change                                                                                                                                                                                                                                          |
| B: discovery                        | `test_single_discovery_has_only_metadata_and_no_fts_dependency`; ID absent from body is discovered without FTS                                                                                                                                                                                                                                        |
| C: pages                            | `test_multiple_pages_have_binary_order_no_duplicates_and_exact_exhaustion`; 57 records, uppercase/lowercase tie behavior, 50+7, repeat determinism                                                                                                                                                                                                    |
| D: validation                       | `test_page_size_and_response_budget_validation`; page sizes 1/50, 0/negative/51/bool/float/null/unknown fields and invalid budgets                                                                                                                                                                                                                    |
| E: lifecycle                        | `test_lifecycle_filters_and_empty_filtered_pages_continue`; all three states, all-state mode, empty pages with continuation                                                                                                                                                                                                                           |
| F: isolation                        | `test_foreign_records_cursors_and_exact_ids_fail_closed`; no foreign contents, wrong-project cursor rejected, preserved typed lookup errors                                                                                                                                                                                                           |
| G: cursor                           | `test_cursor_malformed_oversized_noncanonical_and_unsupported`; Unicode/byte bounds, malformed and duplicate JSON, version, anchor, filter/order errors. `test_valid_cursor_is_a_position_not_authenticated_history` documents unsigned editing                                                                                                       |
| H: concurrent changes               | `test_insertions_between_pages_follow_keyset_not_cross_page_snapshot`; new earlier/later IDs and exhaustion timing. `test_supersession_between_pages_preserves_anchor_and_observed_states`; valid changed-state anchor, later successor                                                                                                               |
| I / J: inspection                   | `test_exact_inspection_provenance_original_text_and_one_hop_lineage`; original wording/labels and direct predecessor/successor. `test_native_multiple_source_labels_are_opaque_and_bounded`; native source labels, no payload fetch. `test_native_identifier_boundary_is_discoverable_and_inspectable`; valid 128-character ID and invalid boundaries |
| K / N: fingerprints and eligibility | `test_null_match_mismatch_provisional_do_not_claim_revision_or_truth`; no HEAD read, no revision comparison invented, null/matching/mismatched/provisional records inspectable, ordinary search unchanged                                                                                                                                             |
| L: bytes                            | `test_exact_utf8_total_response_budgets_include_scope`; Unicode text/fingerprint, exact total fit and one-byte-less failure, total cap. `test_actual_total_ceiling_rejects_large_native_provenance_without_truncation`; 65,536-byte body plus 100 labels rejects above 131,072, database unchanged                                                    |
| Privacy                             | `test_sensitive_content_and_metadata_remain_guarded`; native body/fingerprint/source-label protections                                                                                                                                                                                                                                                |
| M / N: read-only/invariance         | `test_complete_workflow_leaves_database_config_and_search_unchanged`; full dump includes records, events, supersessions and checkpoint generation, config preserved, ranked and empty search unchanged. `test_read_view_rejects_writes_and_missing_database_creation`; independent query-only/URI enforcement                                         |
| O: public STDIO                     | `test_stdio_discovery_schema_errors_recovery_and_fresh_process_cursor`; seven-tool discovery, read-only/input-schema declarations, payload-free errors and continued session, correlation IDs through the existing client, cursor reuse/inspection after process restart                                                                              |
| Compatibility/work bounds           | `test_schema_one_is_not_upgraded_by_inventory_or_inspection`; original bytes preserved. `test_sql_work_budget_fails_closed`; zero admission, initialization interruption and post-open interruption. `test_inventory_query_plan_uses_existing_project_id_record_id_index`; indexed range/no temporary sort                                            |

The unchanged suites retain P4F metadata tests, context/ranking contracts, checkpoint compatibility, request-ID validation/recovery, transaction/storage failures and historical harness coverage. Schema-2/pristine rejection also follows the reused exact schema-3 validator; the new dedicated old-schema byte-preservation test uses schema 1, not a newly tested platform/version matrix.

## Exact commands and observed outcomes

Executed from the repository root; logs/helpers and synthetic workflow outputs remain ignored under `.local/p4g-20261202/`.

```sh
git status --short --untracked-files=all
git log -1 --format='%H %s'
PYTHONPATH=src python3 tests/run_offline.py > .local/p4g-20261202/baseline-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_inspection.py -v > .local/p4g-20261202/red-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_inspection.py -v > .local/p4g-20261202/first-implementation-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_inspection.py -v > .local/p4g-20261202/targeted-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex*.py' -v > .local/p4g-20261202/adapter-tests.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p4g-20261202/full-tests.log 2>&1
PYTHONPATH=src python3 .local/p4g-20261202/workflow.py > .local/p4g-20261202/workflow.log
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4g-20261202/history.log
python3 .local/p4g-20261202/verify_preservation.py > .local/p4g-20261202/preservation.json
python3 -m compileall -q src tests
python3 .local/p4g-20261202/check_docs.py > .local/p4g-20261202/docs-check.json
git diff --check
```

| Run                          | Observed result                                                                                                                                                                                                        |
| ---------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Baseline                     | 393 passed, 23.325 s; zero failures/errors/skips/network audit attempts                                                                                                                                                |
| Red before implementation    | 23 tests, 22 errors, 1 pass, 1.181 s; new tools/read view absent. The one negative guard test could pass on unknown-tool rejection and was not considered implementation evidence                                      |
| First implementation         | 22 pass, 1 failure, 1.340 s: an injected zero SQL-work allowance did not fire the 1,000-instruction callback on a tiny operation                                                                                       |
| Resolution                   | Explicit zero-budget admission rejection; additional probes establish positive-budget initialization and later-read interruption. No existing test or error convention weakened                                        |
| Final targeted               | 23 passed, 1.345 s; zero failures/errors/skips                                                                                                                                                                         |
| Adapter / public STDIO suite | 158 passed, 9.577 s; zero failures/errors/skips                                                                                                                                                                        |
| Full offline suite           | **416 passed**, 23.558 s; zero failures/errors/skips; `Network audit attempts: 0`                                                                                                                                      |
| Public workflow              | 56 distinct IDs across 50+6 pages; three exact inspections; provenance/lineage/scope correct; database/config/search unchanged                                                                                         |
| Historical preservation      | Verifier exit 0; output matches P4E/P4F results; 1,192 private manifest entries match                                                                                                                                  |
| Final static checks          | Compilation/whitespace checks exit 0; 71 local links resolve, fences balanced; AST comparison preserves the P4F scope helper and all five original tool declarations; all 23 new test methods are named in this report |

Syntax, documentation links, whitespace and exact scoped-diff checks are included in final completion evidence. The final commit SHA is reported after committing; it cannot be embedded in its own contents.

## Historical artifacts and original project preservation

All original 35 files under `tests/` retain their baseline hashes. All original tracked paths outside README and the adapter entry module remain unchanged, including frozen core code, transport and historical reports. Relevant private manifests verify: P4A 42, P4B-PREP 27, P4B-CONFIG-ATOMIC 21, P4C qualification 12, P4C predispatch 505, P4C-V2 508, P4D 16, P4E 21, P4F 40 (**1,192 entries**). The original local screenshot-demo and other ignored evidence were not modified by this phase.

| Artifact             | Reverified result                                                                                                                                 |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| P2A registration     | `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33`                                                                                |
| P2B campaign         | `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055`                                                                                |
| Both P2B runs        | `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`; each 128 rows, 5 verified files, independent rescore true, 256 timing samples |
| P2D-O                | `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b`; both stored four-case smokes verify; agent success remains NOT_MEASURED       |
| P2D-W                | Three pilots; `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d`                                                                  |
| P2E-0                | `p2e0-1`, `94091ebc328d03d5eae6fdbdc67303eef25925e9e232eeadda4b9746e614bfb9`                                                                      |
| P4D transport        | `fe3ef143ab3dd878df36834a86e744d76fe9c02da1748392086b7cdae4a6b634`                                                                                |
| Frozen P4C v2 oracle | `c4474a2cb7600b5e4cd4bd82378b526594916db2154b88a7de46d6059520a6b7`                                                                                |

Original `.codex/config.toml` is byte-identical, SHA-256 **`484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`**. Original schema-3 database retains **10 records: 3 active, 7 superseded**, integrity `ok`, zero foreign-key violations, and the identical full logical-dump SHA-256 **`37d6ce422319c315e0774e7f6ff9f655b4867bb5e56be0b64f2e4560edab24d3`**. No new demonstration or inventory/inspection workflow was run against it. Required task-start status/search were read-only use of the existing server; that server still exposed pre-P4F response shapes. Fresh local STDIO subprocesses loaded the new implementation for verification.

Private receipts, databases and helper outputs remain local and uncommitted. A clone can run the committed regression tests; it cannot independently verify historical private run outputs that are not supplied. No remote verification/publication occurred.

## Remaining limits and next authorization

Inventory is bounded discovery, not relevance search or a consistent whole-store snapshot. Sparse filters can require many pages; full schema validation repeats on each call and can dominate cost or hit the work allowance. Unsigned cursors do not prove coverage. Source labels are not fetched/authenticated; inspected assertions can be obsolete or false. Byte ceilings can reject large records, and the existing sensitive-content detector has known limitations. These interfaces provide no deletion, retention, expiry, export or secure erasure.

No inference or agent-efficiency benefit was measured. Existing checkpoint, filesystem trust, concurrency, crash/power-loss and non-Git limitations are unchanged. Restart the MCP process to discover the two new tools and load P4F/P4G code; this phase did not launch a live agent or deploy an alpha.

P4E recommendation 2 is satisfied within this evidence. Any project-reset work, additional maintenance feature, private-alpha launch, release or model experiment requires separate explicit authorization. **Stop after the reviewed local P4G commit; no push or automatic next phase.**
