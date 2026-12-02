# P4E — memory usability and lifecycle gate

2026-12-01, Australia/Perth. **CONDITIONAL GO for a supervised, single-user private developer alpha using disposable or sanitized project data.** This is a readiness assessment, not authorization to launch an alpha, release the tool or run model experiments. Users must opt into writes, verify consequential claims against current source, keep a human-readable decision notebook, and understand the manual whole-store reset and residual-data limits below. General unattended use with sensitive or irreplaceable data is not ready.

The runtime is functionally usable within its tested scope, but retrieval is literal, semantic freshness requires maintenance, and end-user data inspection/removal is incomplete. **INSUFFICIENT EVIDENCE** for representative workflow value, cost savings or product-market fit. The P4C comparison stays closed; P4D is completed. Neither repaired defect was replayed as unresolved work.

## Baseline and scope

Branch `research/episodic-memory-p2e`, clean reviewed P4D HEAD **`7ecf28f47aefe3d893860b1caa5fb6cd270e7b76`**, `fix(codex): validate request IDs before dispatch and correlation`. Initial inventory: 158 tracked files. Locally recorded upstream was thirteen commits behind; no remote query or push. Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64.

Read AGENTS, README, the completed P4A/P4B/P4C/P4D reports, actual adapter/FTS/context/record code and relevant tests. **379 offline tests passed in 21.860 s**, zero failures/errors/skips, network audit attempts 0. Historical registration/rescore verification matches P4D: P2A/P2B/P2D-O/P2D-W/P2E-0 results preserved. Original config and database logical contents were inventoried; SQLite integrity was OK. Actual MCP status reports healthy schema 3 / FTS5; the task-relevant `compatibility` search returns the two maintained policy/config records.

Only README and this report are versioned changes. No production code, existing tests or frozen contract changes. Ignored diagnostics under `.local/p4e-20261201/` use disposable stores. A read-only SQLite backup supplied an isolated inspection snapshot; original records were then copied through public APIs into a separate retrieval store. Ten writes reproduced exact text, kind, polarity, source labels, active/history state and supersession relationships, with new source-event IDs/project identity and capture times explicitly identified as copy metadata. No original timestamp or original formation cost was invented. The primary database was not rewritten or superseded, and no administrative checkpoint is appended.

## Retrieval behavior and bounded comparison

Actual [FTS implementation](../src/episodic_memory/records.py) extracts Unicode alphanumeric terms, quotes them and joins them with **AND**. FTS5 `unicode61` indexes **record text only**, with BM25 and stable ID tie-breaking. There is no stemming, synonym expansion, or record-ID/source-label indexing. Project, active/provisional and fingerprint eligibility filters run before rank/LIMIT; context assembly packs whole records. An empty query is not an inventory request.

Reused the existing P4B-PREP registration's 15 queries, labels and deterministic strategies unchanged on the current ten-record corpus (**3 active / 7 superseded**). Added eight separately reported controls for metadata, absent current status and empty-query behavior. Registration and corpus hash were saved before outcomes. This is a small source-informed diagnostic, not held-out research or a new benchmark campaign. Eleven old answerable queries remain the primary denominator; other controls are not silently added to it.

- **S0:** original query.
- **S1:** remove the prior fixed set of question/function words only.
- **S2:** original query, stripped query, then up to two longest remaining anchor terms; stop at the first nonempty result. Preserve the prior negation/digit-token guards. At most four calls per case.

All use the unchanged public STDIO server on the disposable copy: 1,024 query bytes, 50 results, 8,192 active-context bytes per call, at most 32,768 cumulative context bytes per case. Guards do not prove semantic equivalence: dropping other qualifiers can change the question. No output-dependent tuning or new ranking code was introduced.

| Primary measurement, first repetition | S0 | S1 | S2 |
| --- | ---: | ---: | ---: |
| Queries returning a required record | 8/11 | 8/11 | 10/11 |
| Required-record micro recall | 8/12 (66.67%) | 8/12 (66.67%) | 10/12 (83.33%) |
| Macro recall, mean per-query fraction | 7.5/11 (68.18%) | 7.5/11 (68.18%) | 9.5/11 (86.36%) |
| Relevant selected / all selected records | 8/13 (61.54%) | 8/13 (61.54%) | 10/18 (55.56%) |
| Off-target selections under fixed labels | 5 | 5 | 8 |
| Final empty results | 3/11 | 3/11 | 0/11 |
| Search calls / additional reformulations | 11 / 0 | 11 / 0 | 17 / 6 |
| Cumulative active-context UTF-8 bytes | 20,124 | 20,124 | 27,351 |
| Returned data JSON bytes, canonical serialization | 31,284 | 31,284 | 41,650 |
| Median per-case elapsed ms | 9.726 | 9.796 | 9.901 |
| Nearest-rank p95 per-case elapsed ms | 12.026 | 10.409 | 37.074 |

Macro numerators are sums of per-query fractions, not integer hit counts. Precision is micro precision against the prior narrow topic-ID labels; several off-target records are topically related. Empty-query precision remains undefined, not zero. Timing sums attempted calls per case and includes local client/STDIO overhead; these are eleven observations, not population latency estimates. Context/data bytes are not tokens and do not include the entire MCP wire framing.

Across 23 cases × 3 strategies × 2 repetitions, **174 search calls** produced **69/69 identical repeated deterministic outcomes**, excluding timing. All 138 stored strategy-case observations were independently rescored from returned IDs and registered labels. No context omission occurred. With only three active records there was no candidate-cap or packing-loss explanation for these misses. The ten public copy writes took 19.418 ms summed local adapter time; this is diagnostic copy cost, not original memory formation or agent cost.

| Source-grounded example | Observation |
| --- | --- |
| `How do checkpoints detect modified files?` | S0/S1 empty; exact `compatibility` returns policy v6 plus config v3; S2 reaches `checkpoints` after two empty attempts |
| `How can I configure an empty existing file safely?` | S0/S1 empty; S2 eventually finds config plus continuity via `existing`; exact `config` succeeds |
| `snapshot recovery` | S2 returns continuity after dropping `recovery`, but misses the required policy record: nonempty is not sufficient |
| Singular/plural | Supplemental source-informed probe: `snapshot` returns continuity; `snapshots` returns nothing. Current text contains both `checkpoint`/`checkpoints`, so those two spellings both succeed; that does not imply stemming |
| Exact ID `p3b-continuity-constraints` | Empty despite the record existing; S2 also exhausts four attempts without finding it |
| Source-label fragment `engineering-and-testing` | Empty even though that exact fragment occurs in continuity's provenance; S2's four attempts also fail |
| Explicit history | `history_ids` retrieves requested superseded predecessors with exact state/successor/provenance labels. With a known active ID it also retrieves that record in `explicit_history`, even when active search is empty |
| Missing information | `379`, `P4D`, and `license SPDX` are absent from current memory. `license SPDX` stays empty across four attempted queries (including a case-only normalized duplicate) |
| Inventory | Empty query returns a 252-byte active-context envelope with no records; it does not list the store |

**No retrieval-policy improvement is justified here.** S1 adds no recall; S2 increases recall while lowering fixed-label precision and increasing calls/bytes. Metadata-aware inspection is a narrower usability opportunity than changing the ranker. For current use, choose one exact domain term, check returned provenance, stop after a bounded unsuccessful reformulation and use repository evidence. Do not broaden until a plausible but wrong result appears.

## Semantic freshness and lifecycle burden

Inspected all ten original records and their source labels against current committed reports/source. Findings are deliberately narrower than “all old memory is wrong”:

| Active record | Current assessment |
| --- | --- |
| `p3b-checkpoint-policy-v6` | Tracked-state and legacy constraints remain consistent with source. It explicitly says reviewed through P4A, but also says the verified baseline is 318 tests. That is outdated if consumed as the current baseline; P4D and this run establish 379. Retrieval returns `active`, null fingerprint and `stale=false`, without automatically detecting that semantic age |
| `p3b-final-config-repair-requirement-v3` | Completed P3B-FINAL/LEGACY statements remain correct. “That phase verified 318” and “P3B-FINAL did not establish partial-write safety” are true dated statements, not contradictions. It omits the later P4B-CONFIG-ATOMIC repair and its limitations, so it is incomplete current guidance |
| `p3b-continuity-constraints` | Preserving the earlier 267 tests is a historical minimum, not proof there are only 267 now. Stable safety constraints remain useful; current user scope and source remain authoritative |

No P4C/P4D completion record exists in this corpus. Those earlier phases explicitly preserved the primary database. This is a coverage/maintenance gap, not evidence of a failed write or a newly broken runtime. The previously corrected P4A obsolete instructions remain superseded; this phase does not rewrite them again. No incorrect downstream agent action caused by these records was reproduced.

A separate synthetic Git fixture demonstrates the mechanism through existing APIs:

1. Store a pending-status record and checkpoint at actual fixture revision A.
2. Commit a completed state at actual revision B. `memory_status` remains healthy; searching `pending` returns the old null-fingerprint record as active with `stale=false`. No automatic task-completion inference occurs.
3. The old checkpoint correctly raises `StaleCheckpoint`; checkpoint compatibility and semantic record freshness are different contracts.
4. Explicitly supersede the status record with a source-grounded completed record. Pending active retrieval becomes empty; the old record remains labelled superseded with its successor; changed-content reuse of its ID fails.
5. After explicit review, save generation 2 at B and resume its completed state successfully. No filesystem restoration or stale-check bypass occurs.

These assertions passed in **21 recorded public API calls**, including deliberate rejection/data-control probes. Synthetic fixture states are not claimed as an additional real development episode. Core APIs can bind a record to an explicit revision and filter mismatches; current MCP writes expose no fingerprint option and create null fingerprints. Even a matching fingerprint does not prove truth, and unrelated commits can make strictly revision-bound records unavailable. Existing regression coverage includes this distinction.

Minimal existing-API lifecycle workflow: maintain a short notebook entry with stable record ID, exact source/revision, review scope, current status and pending work. Keep durable constraints separate from transient completion/test-count statements. At a task transition, inspect current source and `memory_search(..., history_ids=[known IDs])`; explicitly supersede each revised assertion using a new ID and preserve its provenance. Verify both the new active retrieval and predecessor history. Save a checkpoint only after reviewing the current HEAD/index/tracked bytes, with the expected generation. After restart, report stale resume and reconcile explicitly rather than forcing it. Update the notebook's current-ID map and README/report together. A new task or commit alone does not perform these steps.

This workflow costs writes, review and verification. P4B-PREP actually needed **four supersession writes for two intended replacements** because initial replacements lost the useful literal term `compatibility`; intermediate versions were preserved. That is demonstrated maintenance burden, not free formation. Current P4E copy/lifecycle timings cannot substitute for human review time or original model inference cost, both **NOT_MEASURED** here.

## End-user data control

The five advertised MCP tools are status, search, record, supersede and checkpoint. Source inspection and disposable calls confirm unsupported list/delete/export/clear/retention tool names fail with `InvalidInput`. No data-control API was added.

| Capability | Current state / user consequence |
| --- | --- |
| List/discover all stored memories | No supported paginated MCP inventory. Text search cannot discover metadata-only matches; users need a known-ID notebook or expert SQLite inspection. Core `get_record` requires a known project/ID |
| Inspect provenance | Search supplies source-event IDs and opaque source labels; known-ID history supplies lineage/state. Source labels are not automatically opened, verified or authenticated |
| Selective deletion | No supported memory deletion API. Direct row deletion is unsafe: records, source events, lineage and checkpoint references have ownership/FK relationships |
| Logical supersession | Supported and tested. It excludes old text from active retrieval but preserves old text, source events and history; it is **not deletion** |
| Retention/expiry | No TTL, automatic expiry or lifetime retention quota. The adapter's 64 MiB database-file safety ceiling is not a retention policy or guarantee over WAL/backups |
| Export | No supported memory export API. SQLite backup/manual inspection is possible for an expert but is not a scoped portable/redacted export workflow; the separate trace tooling is not a memory export feature |
| Clear project store | No public clear/reset command. External filesystem maintenance can remove a closed disposable store; it must account for WAL/SHM, active processes and backups. Do not delete a live main file and assume complete removal |
| Sensitive input | Reviewed-write requirement and narrow pattern guard reject tested unreviewed/credential-shaped input before a source event is added. They do not recognize all sensitive prose or establish informed consent |
| Protection at rest | Local file permissions help; SQLite is not encryption. Copies, backups, ignored receipts and externally retained tool outputs remain separate data locations |

A synthetic non-credential marker was accepted with `reviewed=true`; superseding it left the original text accessible via history and in its source event. This is an explicit retention risk, not a real secret leak. A known credential-shaped **synthetic** string and an unreviewed write were rejected without adding events. The guard must not be advertised as a general redactor.

In another closed disposable store, external removal of the main DB made status unavailable; explicit setup created an empty store. A deliberately retained backup still contained the old record. This demonstrates reset of the active store versus residual copies; it does not prove physical secure erasure, WAL scrubbing, OS snapshot deletion or behavior with other readers. The original project DB and config were untouched. For private-alpha users, any reset must be explicit, owner-controlled, after stopping the MCP process/closing connections, and limited to that project's store artifacts; source files/configuration and independently retained backups are separate. No deletion was performed on real user data here.

## Authentic workflow and strong ordinary controls

The completed **P3B-FINAL two-session empty-config maintenance workflow** is an actual authorized episode, not a new unresolved task. Its [committed report](P3B_FINAL_AGENT_ACCEPTANCE.md) records Session A PID 69764 / thread `01a21c43-87f8-7da3-a381-57c3cdb53707`, and fresh Session B PID 89586 / thread `01a21c82-8f2e-7962-aeef-0602d7534eb2`. A stored the requirement and generation-1 checkpoint; B resumed it and retrieved active/historical policy before writing tests and the fix at `4c15b05`. The original requirement is still present as superseded history. No historical fix was re-executed for this investigation.

The two already-authorized local research event receipts still match their committed SHA-256 values; only byte hashing was needed, not personal-chat access or new session scraping. This corroborates preservation of the reported evidence, not independent authenticity or causal memory benefit. The original report records A's **13 searches / 10 empty**, B's **1 search / 0 empty**, and B's actual checkpoint resume before editing. Those are historical measurements, not fresh P4E agent results.

A strong ordinary repository/report workflow can now recover the requirement, provenance and implementation history. Three source-informed operations—scoped report `rg`, `git log` for the configuration tests, and `git show 4c15b05` for source/tests—returned **15,998 output bytes** in **35.282 ms summed command time** here. Their exact argv and output hashes are retained locally. This excludes reading/comprehension, initial discovery and model costs; the operator already knew useful paths. It is not a blinded control or comparison with original agent latency.

No independently verified contemporaneous standalone notebook for that pair was established here. A maintained notebook could carry the same IDs, requirements and source links; treating that as a measured original control would be hindsight. Current reports and Git demonstrably contain the needed engineering information. Memory supplied convenient continuity in one observed workflow, but necessity, representative long-horizon benefit and reduced total cost remain **INSUFFICIENT EVIDENCE**. Do not add a synthetic task or restart P4C to force a stronger claim.

## At most three engineering recommendations

These are proposals for separate authorization; none is implemented here. Complexity estimates are qualitative, not measured schedules. Priorities weigh correctness/user control before recall scores.

| Priority / narrow change | Demonstrated problem or explicit risk; user benefit | Independent acceptance criteria | Existing coverage / complexity / limits |
| --- | --- | --- | --- |
| 1. Explicit freshness scope in memory responses, paired with the completion/supersession workflow above | Null-fingerprint pending state survives a real fixture commit as `stale=false`; original active guidance lacks later status. Make unverified semantic freshness visible without pretending to infer completion | Null-fingerprint records visibly state revision/semantic freshness is unverified; known historical state stays labelled; current claims are source-reviewed before supersession; no automatic truth inference, stale-check bypass or retrieval-policy change. Test changed source, unchanged source, active and superseded cases | `test_revision_and_unknown_current_fingerprint`, checkpoint compatibility tests, `test_explicit_revision_preserves_history_and_negation`. Small adapter/docs change; adds response bytes and tests. Human review/update burden remains; labels cannot guarantee agents heed them |
| 2. Bounded read-only inventory and exact-ID inspection | Existing IDs/source labels can be unsearchable and an empty query lists nothing. Let users find stored assertions and inspect provenance without guessing words | Deterministic project-scoped pagination, at most 50 metadata rows per page and explicit byte limits; exact ID lookup exposes state, predecessor/successor and source labels; active/history separated; denied cross-project IDs; no silent truncation or state mutation. Preserve current FTS behavior | Retrieval project/state/limit tests, adapter source-label/history tests and core `get_record`. Medium: bounded cursor/read API plus adapter tests. Does not solve semantic NL recall, verify opaque labels, or provide deletion/export |
| 3. Explicit owner-controlled whole-project reset workflow/command | No supported clear operation; supersession preserves sensitive content and backups survive main-store removal. Give users a supported way to retire the current store | Require a stopped/cooperatively quiescent adapter, explicit confirmation and validated project-local paths; refuse symlink/unsafe path/known lock conflicts; limit removal to identified store/sidecars, preserve source/config, report partial failure accurately. Verify subsequent empty setup; explicitly disclose retained exports/backups and absence of secure-erasure guarantees | Adapter symlink/path/missing-store tests; new fixture reset/backup observation. Medium, with concurrency review. No promise about uncooperative readers, forensic erasure, OS snapshots or selective cascading deletion; those are outside this narrow change |

Selective deletion, automatic retention, export, embeddings and retrieval/ranking redesign are deliberately not bundled into these proposals. They remain disclosed gaps rather than additional recommendations. The observed S2 precision loss does not support shipping its fallback policy.

## Alpha conditions, verification and stop

A private alpha must remain supervised and opt-in, with sanitized/disposable data, a known-ID notebook, source verification before consequential action, explicit lifecycle maintenance and documented residual-data handling. The owner must accept literal retrieval and missing list/export/delete controls. No unattended sensitive-data retention, shared-host isolation claim, economic-benefit claim or production release is justified. The three proposals are the bounded next engineering priorities; authorization must specify which, if any, proceeds. This verdict grants neither model spend nor an alpha launch.

Commands/checks actually run include:

```sh
git status --short --branch
git log -1 --format='%H %s'
PYTHONPATH=src python3 tests/run_offline.py > .local/p4e-20261201/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4e-20261201/history.log
cmp .local/p4d-20261201/history-after.log .local/p4e-20261201/history.log
PYTHONPATH=src python3 .local/p4e-20261201/prepare.py
PYTHONPATH=src python3 .local/p4e-20261201/run_diagnostics.py
PYTHONPATH=src python3 .local/p4e-20261201/lifecycle.py
rg -n 'existing.empty|Session A|Session B|generation 1|preserv' docs/P3B_FINAL_AGENT_ACCEPTANCE.md docs/P4B_CONFIG_ATOMIC_REPAIR.md
git log --format='%H %s' -- tests/test_codex_config.py
git show 4c15b05 -- tests/test_codex_config.py src/episodic_memory_codex/__init__.py
```

Supplemental local Python checks recorded corpus copying, the `snapshot`/`snapshots` pair, independent rescoring, receipt hashes and original-store integrity. Only existing tests ran: **379/379**, zero failures/errors/skips. Disposable assertions are investigation evidence, not newly added regression tests. No dependencies, new runtime/data-control APIs, live agent comparison, paid service, UI change or network lookup was used. Original config/database preservation, documentation links and historical receipt manifests are checked before commit. No original-store checkpoint is saved because this phase explicitly prohibits rewriting that store.

Final checks passed with `PYTHONPATH=src python3 .local/p4e-20261201/final_checks.py` and `git diff --check`: **157/158 initial tracked files unchanged**, only README updated plus this report; all production source/tests and P4D's repair remain byte-identical. **61 local links** resolve; Markdown fences/whitespace and prior README history/examples are preserved. Historical private manifests verify **42 + 27 + 21 + 12 + 505 + 508 + 16 files**. Real config bytes and primary database logical contents are unchanged; integrity is OK. A narrow credential-literal scan passes, without implying comprehensive secret detection. Full runtime tests were not repeated for documentation edits.

Private raw records, databases, copy receipts and diagnostic scripts remain ignored in a mode-0700 phase directory; a Git clone includes the report, not those raw artifacts. The **21-file** completion manifest SHA-256 is **`db00168504ecd5efbfd2847b6cf4a47e97a5fbf9f3bc67b9ba75337932c60e24`**. It covers top-level non-database receipts, excluding itself, later commit receipts and disposable fixture trees. Hashes establish byte identity, not independent review. The final reviewed local documentation commit is recorded separately to avoid self-reference. Stop after P4E; no push, release or automatic next phase.
