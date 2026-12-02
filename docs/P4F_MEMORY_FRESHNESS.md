# P4F — explicit memory freshness and verification scope

2026-12-02, Australia/Perth. **PASS within the additive adapter-response contract. P4E recommendation 1 is satisfied.** Returned memory now explicitly distinguishes lifecycle state, fingerprint comparison and unverified semantic freshness. All **379 unchanged baseline tests plus 14 new tests pass: 393 total**, with zero failures, errors, skips or network audit attempts. This is a representation and workflow repair, not automatic freshness detection, factual verification, justified reliance or demonstrated efficiency improvement.

Only a reviewed local commit is authorized. No push, release, private-alpha launch, live model experiment or automatic next phase. P4E recommendations 2 and 3 remain excluded.

## Actual baseline and changes

Clean starting branch `research/episodic-memory-p2e`, HEAD **`880a83be46f8f95d3b2e55e0c65fe6edd828c80e`**, `docs: record P4E memory usability and lifecycle gate`. This is the completed P4E documentation commit, not the earlier P4D implementation commit. The final commit is identified in the completion response and Git history; a commit cannot contain its own SHA.

Read AGENTS, README, the [P4E gate](P4E_MEMORY_USABILITY_GATE.md), relevant [P4A](P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md), [P4B-PREP](P4B_PREP_MEMORY_LIFECYCLE.md), [configuration repair](P4B_CONFIG_ATOMIC_REPAIR.md), [P4C qualification](P4C_CODING_TASK_QUALIFICATION.md), [predispatch](P4C_PREDISPATCH_READINESS.md), [P4C closure](P4C_V2_FEASIBILITY_DECISION.md), [P4D repair](P4D_REQUEST_ID_REPAIR.md), and the actual adapter/core/contracts/tests. P4C remains closed and P4D completed.

Inventoried 159 tracked files and the existing local evidence. Initial Git status had no tracked or untracked changes. Ignored databases, config, historical receipts and the separate local screenshot demonstration remain local and preserved. The initial full suite passed 379 tests in 22.302 s. Environment: Python 3.14.5, SQLite 3.53.4 with working FTS5, macOS 27.0.1 arm64; other versions/platforms were not newly tested.

Exactly four versioned paths change:

| File | Change |
| --- | --- |
| [Adapter](../src/episodic_memory_codex/__init__.py) | One scope-description helper and additive envelope assembly; no extra source, Git or database reads |
| [Freshness tests](../tests/test_codex_freshness.py) | 14 regressions using disposable stores/Git repositories and actual STDIO processes |
| [README](../README.md) | Current status, report link and response/workflow limitation |
| This report | Investigation, contract, evidence and lifecycle workflow |

No existing test, core runtime file, schema, transport, configuration implementation, registration or historical report changes. No original memory record, supersession or administrative checkpoint was written.

## Root cause and existing response path

P4E demonstrated an interpretation gap: an active null-fingerprint assertion survives a changed source and is returned with `stale=false`. This means it passed the existing selection policy, not that the source still supports it. The existing `data_role=untrusted_historical_data` warning did not expose verification scope explicitly.

| Stage | Existing behavior, retained unchanged |
| --- | --- |
| Stored record | `RecordInput.repository_fingerprint` is an optional caller-supplied string, persisted on the record. Source events have separate metadata; there is no inferred truth or automatic source monitoring. MCP writes have no fingerprint argument and create null-bound records. `source_ref` is an opaque label, never opened automatically |
| Eligibility/retrieval | `RecordStore._retrieve_snapshot` filters project, lifecycle and fingerprint **before** BM25 ordering and LIMIT. Default eligibility is active plus null fingerprint or equality with the caller's current fingerprint. Mismatches require native `include_stale=True`; MCP active search does not expose that option |
| Revision flag | Native `RetrievalMatch.stale` means a non-null stored fingerprint differs from the supplied current fingerprint. A null fingerprint is not flagged stale, even without revision evidence. These strings are caller assertions, not authenticated source provenance |
| Context | `ContextAssembler` uses one read snapshot, excludes ineligible records, packs complete records in existing deterministic order and emits frozen format 1 / `current-v1`. Every eligible packed record has the existing `stale=false`; the exact UTF-8 payload and omissions consume its context budget |
| MCP | Search passes the adapter's observed Git HEAD, or existing `unborn` fallback. Extra provenance and up to five exact known-ID history records are separate reads outside the context budget. History may be active, provisional or superseded; its stored state, predecessor, successor, text and sources remain intact |
| Checkpoint | Native revision/record eligibility and adapter HEAD/index/tracked-byte compatibility remain separate checks. Successful resume verifies that supported continuation contract, not the meaning of selected assertions. Incompatible resumes still fail closed |

The [P3A interface](P3A_WORKING_INTEGRATION.md) fixes the existing meanings and limits. Tool input schemas forbid extra arguments; the adapter has no closed output schema prohibiting an additive outer field. P1C context format, P1D checkpoint serialization, stored records and research contracts are frozen and unchanged. Historical hash verification confirms that boundary.

## Additive response contract and design

The concise design was recorded before source changes in local `design-before-implementation.md`. Every successful MCP tool-data response now adds **`verification_scope`**, `format_version=1`. Existing fields remain unchanged; error responses do not gain this field.

| Field | Meaning |
| --- | --- |
| `observed_repository_fingerprint` | Git HEAD already observed by this operation, otherwise null. The `unborn` sentinel is not treated as revision evidence. Writes do not observe HEAD and report null here |
| `revision_scope` | Fixed `stored_fingerprint_vs_observed_HEAD_only`; no working-tree, source-content, semantic or provenance authentication implied |
| `semantic_freshness` / `factual_truth` | Both always `unverified`; no success state is invented |
| `reliance` | `review_current_sources`; a required review step, not a claim that review occurred |
| `notice` | Explicitly states that active state, `stale=false` and fingerprint matches do not verify current truth, and checkpoint compatibility is separate |
| `records` | Section-keyed lists containing `record_id`, `lifecycle_state` and `revision_compatibility` |

Record sections are `record` for write/supersede (including idempotent replays), `active_context` and `explicit_history` for search, and `selected` for resume. Status/save return no record objects and have empty scope groups. Empty search groups remain explicit empty lists. Metadata describes only returned records, not omitted candidates or the entire database.

`revision_compatibility` is `unverified` if the record is unbound or no HEAD was observed; otherwise it is `match` or `mismatch` by exact equality. Existing payloads retain the bound fingerprint. A match establishes only that comparison, even when tracked source is dirty. An explicit-history mismatch does not promote that record into active retrieval. No comparison is attempted on a write response, including a native-record replay.

The helper consumes already-returned values without rereading records or HEAD. It preserves each section's own lifecycle observation. A regression deliberately supersedes a record between context assembly and history reads: scope correctly reports active in the earlier context and superseded in later history. This documents the existing absence of a tool-wide snapshot; it does not promise a new consistency guarantee.

Rejected alternatives: changing the frozen `stale` meaning/context shape; automatically binding all MCP writes to HEAD; scanning source labels; inferring completion or truth; automatic supersession; and broader retrieval changes. Each would alter contracts or exceed the authorized scope. A notice alone would omit the per-record revision/lifecycle distinctions.

## Disposable before/after evidence

An isolated Git fixture recorded `pending-v1`, `Maintenance is pending.`, at revision A **`2e24121dead4193c3e42ee8e5d842eedb3d4c63f`**, with source label `synthetic:requirement.txt@` followed by that actual SHA. Its source was then changed to completed and committed at B **`23d5f46184f634b56f743cbeba7dfabe256a43d9`**. No original project data was used or changed.

Before repair, searching at B returned this excerpt:

```json
{"record_id":"pending-v1","text":"Maintenance is pending.","state":"active","repository_fingerprint":null,"stale":false}
```

After repair, that object is unchanged. The new scope includes these excerpts:

```json
{
  "format_version": 1,
  "revision_scope": "stored_fingerprint_vs_observed_HEAD_only",
  "semantic_freshness": "unverified",
  "factual_truth": "unverified",
  "reliance": "review_current_sources",
  "records": {
    "active_context": [{"record_id":"pending-v1","lifecycle_state":"active","revision_compatibility":"unverified"}],
    "explicit_history": [{"record_id":"pending-v1","lifecycle_state":"active","revision_compatibility":"unverified"}]
  }
}
```

These are excerpts, not complete wire objects. The complete stored before/after outputs compare identically after removing only `verification_scope` and canonicalizing JSON. Serialized tool data grew **1,444 → 2,126 UTF-8 bytes (+682)**. The old assertion remains retrievable; the change makes its lack of verification explicit. The new tests separately demonstrate stale checkpoint rejection and reviewed supersession.

## Existing-API source-review and supersession workflow

Use the following workflow only in a separately selected disposable project for practice. This phase did **not** apply it to the real database.

1. Inspect the authoritative requirement/source/report and actual `git rev-parse HEAD`; also inspect the relevant tracked edits. Record the stable record ID, exact source path/section and reviewed revision in a contemporaneous notebook. For an uncommitted source, identify that condition and the exact reviewed artifact rather than inventing a commit. Labels and `reviewed=true` assert caller review; they do not authenticate it.
2. Separate durable constraints (for example, “Do not bypass stale checkpoint rejection”) from transient claims (“Maintenance pending as observed at revision A” or “393 tests passed in this recorded run”). Qualify each transient observation with source, revision and observation scope; never present a historical test count as automatically current.
3. Call `memory_record` with a stable ID, meaningful source label, explicit wording and `reviewed=true` only after sensitivity/content review. For example, `record_id=status-v1`, `kind=observation`, `text=Maintenance pending as observed at revision A.`, `source_ref=requirement.txt@<actual-A>:reviewed-section`. Replace the notation with the observed revision; the adapter still stores a **null record fingerprint**. Writing a SHA in a source label does not bind revision eligibility.
4. At continuation, use `memory_search` with specific literal terms and `history_ids=["status-v1"]` for known historical evidence. Inspect current source, Git history and reports before relying on it. Search matches, absence of matches, active labels and even fingerprint equality cannot decide semantic validity. Use ordinary repository search when evidence is missing; do not invent it.
5. After source inspection establishes an explicit revision, call `memory_supersede` with **new** `record_id=status-v2`, `supersedes=status-v1`, revised wording, exact source/reviewed revision B and `reviewed=true`. Preserve important durable constraints and useful literal terminology. Do not reuse an old ID for different content. Supersession retains the old assertion and its source; it does not correct historical bytes or delete sensitive data.
6. Search for the current assertion and retrieve both IDs explicitly. Verify `status-v2` is active with `supersedes=status-v1`, `status-v1` is superseded with `superseded_by=status-v2`, and both texts/source labels are correct. Update the notebook's current-ID mapping and engineering documentation. Scope should still report semantic freshness and truth as unverified: the runtime does not certify the review.
7. Attempt checkpoint resume through the existing API. On `StaleCheckpoint`, stop relying on the saved continuation. Review current HEAD/index/tracked source, retained memory and pending work; reconcile explicitly. After review, save a new checkpoint ID with the actual expected generation and eligible active record IDs, then verify resume. Do not patch checkpoint bytes, fabricate fingerprints, restore files silently or retry around the check. Concurrent generation conflicts require another review. Legacy Git checkpoints also require explicit replacement; non-Git and untracked/ignored-file limits remain.
8. Human review remains necessary because sources may be incomplete, claims ambiguous, requirements superseded, and notebook/memory updates forgotten. These operations cost review time and writes; no cost savings or automatic maintenance is established.

## Acceptance criteria and observed tests

New tests reside in `FreshnessScope` in [test_codex_freshness.py](../tests/test_codex_freshness.py). Existing tests were not weakened or edited.

| Requirement | New test method(s) and evidence |
| --- | --- |
| A / C: null, unchanged source | `test_null_fingerprint_and_unchanged_source_remain_unverified`; repeat responses identical; write and search never assert semantic verification |
| B: changed source | `test_committed_source_change_does_not_verify_assertion_or_bypass_checkpoint`; actual A→B commit, retained assertion and rejected checkpoint |
| D: matching fingerprint | `test_bound_match_is_only_head_equality_even_with_dirty_source`; native bound record, dirty tracked source, match with unverified semantics |
| E: mismatch | `test_mismatch_excluded_but_explicit_history_and_native_opt_in_preserved`; active exclusion, known-ID history mismatch, native opt-in stale flag, mandatory-context rejection |
| Revision absence | `test_unborn_sentinel_does_not_claim_revision_verification`; existing sentinel eligibility preserved but comparison remains unverified |
| F / G: historical lineage | `test_supersession_retains_text_provenance_lineage_and_history_labels`; predecessor/successor/source/text retained; active explicit history and replay of a superseded record labelled correctly |
| Historical provisional state | `test_provisional_history_does_not_become_active`; exact-ID visibility does not confer active eligibility |
| I: project/errors | `test_project_isolation_and_unknown_history_fail_closed`; no foreign record in output or metadata; exact existing `ProjectMismatch`/`InvalidInput` errors |
| H / I: core bytes/order | `test_exact_context_bytes_budget_selection_and_single_head_observation`; exact native payload at full-fit and one-byte-less budgets with multibyte text; metadata IDs follow selected order; one HEAD read |
| Snapshot honesty | `test_metadata_preserves_separate_context_and_history_snapshot_states`; no fabricated tool-wide consistency |
| H: response cap | `test_metadata_counts_in_total_utf8_response_boundary_without_truncation`; exact total limit succeeds, one byte less rejects with the existing payload-free error |
| H: cardinality/IDs | `test_candidate_and_history_caps_bound_metadata`; 51 native candidates with 128-byte IDs, 50 selected, five 80-byte history IDs; sixth history ID rejected |
| I: health/continuation distinction | `test_status_and_checkpoint_do_not_certify_selected_assertions`; healthy DB and compatible resume still report assertions unverified; exact continuation preserved |
| I: public fresh process | `test_public_stdio_fresh_process_search_and_resume_preserve_scope`; real MCP write, process exit, new process search/resume, preserved correlation IDs through existing client checks |

The unchanged suites additionally cover request-ID validation/recovery, source secrecy, malformed arguments, empty results, context overflow, checkpoint generation/stale/legacy compatibility, SQLite failures, restart and all frozen research behavior.

## Commands and results

Executed from the repository root; raw local evidence is under ignored `.local/p4f-20261202/`. Shell redirections below identify actual saved logs. No package installation or model/API call occurred.

```sh
git branch --show-current
git log -1 --format='%H %s'
git status --short --untracked-files=all
PYTHONPATH=src python3 tests/run_offline.py > .local/p4f-20261202/baseline-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_freshness.py -v > .local/p4f-20261202/red-tests.log 2>&1
PYTHONPATH=src python3 .local/p4f-20261202/compare.py before
# Following the source change:
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_freshness.py -v > .local/p4f-20261202/green-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_freshness.py -v > .local/p4f-20261202/targeted-tests.log 2>&1
PYTHONPATH=src python3 .local/p4f-20261202/compare.py after > .local/p4f-20261202/response-comparison.json
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex*.py' -v > .local/p4f-20261202/adapter-tests.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p4f-20261202/full-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4f-20261202/history.log
python3 .local/p4f-20261202/verify_preservation.py > .local/p4f-20261202/preservation.json
python3 -m compileall -q src tests
python3 .local/p4f-20261202/check_docs.py > .local/p4f-20261202/docs-check.json
git diff --check
```

| Run | Observed outcome |
| --- | --- |
| Baseline | 379 passed, 22.302 s; zero failures/errors/skips/network attempts |
| Red, unchanged adapter | 14 tests: 1 failure, 13 errors, 0.859 s; scope absent and no metadata byte increment. Source/test/log/design hashes retained before implementation |
| First implementation run | 13 pass, 1 error, 1.162 s: new test incorrectly expected `InvalidInput` for foreign-project history; corrected to existing `ProjectMismatch`, without changing production error behavior |
| Final targeted | 14 passed, 1.202 s; zero failures/errors/skips |
| Adapter / public STDIO regressions | 135 passed, 8.324 s; zero failures/errors/skips |
| Full offline | **393 passed**, 22.421 s; zero failures/errors/skips; `Network audit attempts: 0` |
| Historical verifier | Exit 0; output byte-identical to P4E, including independent P2B rescoring |
| Preservation | 1,152 historical manifest entries verified; original logical DB/config unchanged |
| Syntax / whitespace / docs | `compileall` and `git diff --check` exit 0; 75 local links resolve, Markdown fences balanced |

The first local output-comparison helper compared Python tuples against JSON arrays and failed; canonical byte comparison corrected the helper, not the response. A preservation check attempted while the full suite was still running detected that suite's temporary untracked fixture files. After the suite cleaned them up, the unchanged check passed; no unrelated changes were deleted or ignored to force success. Final syntax, whitespace, documentation links and scoped-diff checks are recorded in the local completion evidence.

## Historical and original-state preservation

All original 34 files under `tests/` retain their initial hashes. All original tracked paths outside README and the adapter retain their initial hashes. Relevant private manifests pass: P4A 42, P4B-PREP 27, P4B-CONFIG-ATOMIC 21, P4C qualification 12, P4C predispatch 505, P4C-V2 508, P4D 16 and P4E 21 files (**1,152 total**). Earlier private receipts remain ignored. The separate screenshot-demo directory was not changed by this phase.

| Registration/result | Reverified SHA-256 or observation |
| --- | --- |
| P2A | `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33` |
| P2B | `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055` |
| Both P2B results | `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`; each 128 rows, 5 files, 256 timing samples, independent rescore true |
| P2D-O | `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b`; both stored 4-case smokes verify, agent success NOT_MEASURED |
| P2D-W | 3 pilots, `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d` |
| P2E-0 | `p2e0-1`, `94091ebc328d03d5eae6fdbdc67303eef25925e9e232eeadda4b9746e614bfb9` |
| P4D transport | `fe3ef143ab3dd878df36834a86e744d76fe9c02da1748392086b7cdae4a6b634` |
| Frozen P4C v2 oracle | `c4474a2cb7600b5e4cd4bd82378b526594916db2154b88a7de46d6059520a6b7` |

Original `.codex/config.toml` remains byte-identical: SHA-256 **`484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`**. Original schema-3 database retains **10 records, 3 active and 7 superseded**, `PRAGMA integrity_check=ok`, zero foreign-key violations, and the same canonical logical dump SHA-256 **`37d6ce422319c315e0774e7f6ff9f655b4867bb5e56be0b64f2e4560edab24d3`**. Database preservation is measured logically across all tables, not a claim about SQLite page/WAL housekeeping. No original checkpoint or record was added, removed or revised. Generic AGENTS checkpoint-at-task-end guidance is overridden by this phase's explicit prohibition.

Private raw evidence and helper scripts remain local, uncommitted; a fresh clone can run the committed regression tests but cannot independently verify absent historical private receipts. The completion manifest hashes this phase's local evidence, not its own contents.

## Resource implications, limitations and next authorization

The original context budget remains 256–32,768 UTF-8 bytes at the adapter; frozen core packing is unchanged. Scope joins provenance/history **outside** that context budget but **inside** the unchanged 131,072-byte serialized tool-data ceiling, before sensitive-content and total-size guards. JSON-RPC wrapping still adds separate overhead. An oversized result raises `BudgetExceeded`; nothing is silently truncated. A response previously very near the ceiling can now fail because it includes the new metadata. Existing write operations commit before final response checks; a response failure is not proof that a write rolled back. The existing same-ID retry/review contract still applies.

Scope describes at most 50 active plus 5 history entries, 50 selected checkpoint records, or one written record. Native IDs are bounded to 128 ASCII bytes; adapter history IDs to 80. A serialized maximum-length search-scope construction with 64-character HEAD, 50 active IDs and five superseded history IDs is **11,830 bytes**, a **11,852-byte** outer-field increment. The long-ID/candidate test also enforces a 16 KiB scope bound. This is a format/cardinality bound, not a new configurable allocation or a process-RSS guarantee. Added work is linear in returned records, with no extra I/O; production latency, token cost, human maintenance cost and comparative efficiency are **NOT_MEASURED**.

Revision compatibility is only the stated fingerprint comparison. Lifecycle is the stored active/provisional/superseded state. Semantic freshness and factual truth remain unverified. Justified reliance requires current source review and context-specific judgment; it is not a machine-certified status. Record fingerprints are caller-supplied evidence, not authentication. Existing HEAD observations can race with repository changes; separate history reads can observe later state. Checkpoint compatibility has its own bounded checks and does not restore files or establish truth. No stronger concurrency, crash or power-loss guarantee is introduced.

Restart an existing MCP process to load the new adapter code. No live Codex behavior or proof that a model heeds the warning was tested. The original memories were intentionally not refreshed, so dated guidance remains dated. The feature does not repair omissions, literal-query usability, missed supersession or sensitive-data retention.

**Next gate:** explicit authorization is required for any further engineering work or deployment. Inventory/exact lookup and safe reset remain separate P4E proposals, not delivered features. No deletion, export, retention, retrieval optimization, automatic rewriting, embeddings, dependencies, model campaign, release or private-alpha launch is included. Stop after this local P4F commit.
