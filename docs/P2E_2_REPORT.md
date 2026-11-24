# P2E-2 prospective trace feasibility report

2026-11-24. **Decision C — SOURCE ACCESS REQUIRED. REAL TRACE PENDING.** Format/import/verification checks pass within the documented local boundary (technical capture readiness A). No authentic approved session export was supplied or imported, so authentic provenance/completeness and information-value feasibility remain unverified. This is not a memory-benefit result or authorization to execute the proposed comparison.

## Baseline and scope reconciliation

Initial branch `research/episodic-memory-p2e`; clean HEAD **`623682cf36c9d6cdbc72cc350500d784536a6a2a`**. AGENTS.md and all four P2E-1 documents were read. The requested “four uncommitted P2E-1 documents” were already committed in that SHA and published by the preceding explicit user request. `git log -1 --format='%H %s' -- docs/P2E_1_REPORT.md` confirmed their existing commit. They were inspected and preserved; no duplicate or empty P2E-1 commit was created, and no history was rewritten.

The final user instruction requests GitHub updates alongside this phase, superseding the pasted no-push restriction for reviewed code/docs. It does not authorize upload of session traces. The new phase source/tests/documents are committed separately from routine README/AGENTS/roadmap synchronization; exact commit SHAs and verified remote state are returned after creation, because a commit cannot contain its own SHA. Original phase reports retain their historical local/uncommitted-state statements.

Preflight inventoried 215 existing repository and local-evidence files in ignored `.local/p2e2-20261124/before.json`. No unrelated tracked or untracked change was present. The only planned existing-file edits are README, AGENTS and roadmap for status/publication; every historical benchmark, result, old test, runtime source and prior phase report remains unchanged.

## Deliverables and design

| New file | Scope |
| --- | --- |
| [P2E_2_TRACE_PROTOCOL.md](P2E_2_TRACE_PROTOCOL.md) | Versioned observable event/batch schema, manual authorization/redaction workflow, resource limits and integrity limitations |
| [P2E_2_INFORMATION_VALUE.md](P2E_2_INFORMATION_VALUE.md) | H1 preservation versus H2 recovery-efficiency hypotheses, nulls and counterevidence |
| [P2E_2_COMPARISON_PLAN.md](P2E_2_COMPARISON_PLAN.md) | Prospective equal-access A/B/C/D controls, trusted oracles, full cost and uncertainty design |
| P2E_2_REPORT.md | Exact observations, test mapping and scientific stop/go |
| [episodic_trace/__init__.py](../src/episodic_trace/__init__.py) | Strict JSON validator, local import and SQLite archive verification, independent of the memory runtime |
| [episodic_trace/__main__.py](../src/episodic_trace/__main__.py) | Explicit validate/import/verify CLI; no automatic capture |
| [test_trace.py](../tests/test_trace.py) | 24 tests using synthetic parser/storage records only |

Public functions are `validate(batch, prior=())`, `read_batch(path)`, `import_batch(source, destination)`, and `verify(path, expected_head=None)`; errors are `TraceError`. `prior` must contain previously validated events; ordinary users use import for incremental validation. Existing research/runtime APIs are unchanged. No new dependency, retrieval policy, model call, session scraper or synthetic research benchmark.

Atomic append batches bind canonical JSON and previous head using SHA-256. SQLite transactions, schema identity, update/delete rejection and expected-head checks preserve earlier committed records through tested failures and writer races. Separate original records/annotations prevent later analysis from structurally becoming earlier evidence. Unknown measurements remain null; zero is an observed value. Outputs provide counts/gaps/unknowns rather than raw content. Original source authorization, timestamps and reported metrics still require review; they are not authenticated by the importer.

Bounds: 1 MiB per batch, 64 KiB serialized event, 32 KiB content, 100 events/batch, 128 batches, 4096 total events, 8 MiB total canonical bodies and a 32 MiB physical file precheck; SQLite timeout 3000 ms. No always-on process. Standard-library-only tooling, no installations. New archive files are mode 0600; parents/backups remain user responsibilities. Source/database operations are confined to ignored `.local/`; no imported traces were added to Git.

## Exact verification observations

Environment: Python **3.14.5**, Clang 21.0.0; SQLite **3.53.4**; `macOS-27.0.1-arm64-arm-64bit-Mach-O`. No broader platform support or power-loss guarantee was established.

Commands executed from the repository root:

```sh
git status --short
git branch --show-current
git rev-parse HEAD
git log -1 --format='%H %s' -- docs/P2E_1_REPORT.md
PYTHONPATH=src python3 tests/run_offline.py > .local/p2e2-20261124/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p2e2-20261124/baseline-history.log
PYTHONPATH=src python3 -m unittest discover -s tests -p test_trace.py -v > .local/p2e2-20261124/new-tests-1.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_trace.py -v > .local/p2e2-20261124/new-tests-2.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p2e2-20261124/full-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p2e2-20261124/final-history.log
python3 -m compileall -q src/episodic_trace tests/test_trace.py
git diff --check
```

| Execution | Observed result |
| --- | --- |
| Unchanged baseline | **216 tests passed in 10.239s**, 0 failures/errors/skips; network audit attempts 0 |
| Initial new tests | **21 tests passed in 3.486s**; no failures/errors/skips |
| Expanded malformed-input/file-size/hash-chain coverage | **24 tests passed in 3.512s**; no failures/errors/skips |
| Complete final suite | **240 tests passed in 13.077s**, 0 failures/errors/skips; network audit attempts 0 |
| compileall and tracked diff whitespace | Exit 0 |

The additional new-test run followed added adversarial cases and path/diagnostic hardening; no failed old test was changed or disabled. Unit fixtures are temporary and cleaned up. Their timelines, decisions and synthetic source digests are fabricated **test inputs**, explicitly labeled `synthetic_test`, never presented as observed real-world episodes. A subprocess with socket audit denial separately exercised import/verify; recorded command text was checked to remain inert. Socket denial is a test boundary, not a hostile-code sandbox.

## Requirements to observed tests

All names below are methods of `test_trace.TraceTests`; full method-level output is in the logs above.

| Requirement | Tests |
| --- | --- |
| Exact original text, negation/numbers, restart and continuation batches | `test_roundtrip_restart_and_exact_original_bytes`, `test_explicit_supersession_does_not_erase_history` |
| IDs/order/earlier source references and task isolation | `test_order_duplicates_and_forward_references`, `test_tool_results_require_call_and_outcomes_are_typed` |
| Separate annotations, missing observations and uncertain clocks | `test_annotations_cannot_become_original_evidence`, `test_unknowns_and_clock_regressions_not_fabricated` |
| Measured zero versus unknown, numeric/currency validation | `test_metrics_unknown_zero_negative_bool_and_currency` |
| Strict version/JSON/shape, no unexpected reasoning fields | `test_strict_json_version_and_unexpected_reasoning_field`, `test_malformed_shapes_return_only_trace_errors` |
| Authorization/redaction attestations, source links, typed payload-free diagnostics | `test_source_authorization_redaction_and_privacy_guards` |
| Consultation versus availability and path controls | `test_file_visibility_is_not_access_and_paths_reject_escape`, `test_missing_local_path_symlink_hardlink_fifo` |
| Unicode, exact content/input byte limits, event/batch/trace ceilings | `test_unicode_and_exact_content_limit`, `test_batch_event_and_byte_limits`, `test_total_resource_limits_preserve_previous_batch` |
| Version/schema compatibility and append-only SQL behavior | `test_schema_and_append_only_constraints` |
| Integrity, rollback-to-prefix limits, expected head | `test_tamper_and_truncation_need_trusted_head`, `test_broken_chain_even_with_valid_body_hash` |
| Trace/origin separation and duplicate-import conflicts | `test_wrong_trace_origin_head_and_duplicate_import` |
| Failed insert/commit rollback and previous state usability | `test_partial_insert_and_commit_failure_roll_back` |
| Actual lock timeout and two-process competing append | `test_busy_and_concurrent_process_conflict` |
| Physical size precheck, corrupt storage and file permissions | `test_physical_size_corruption_and_private_file_mode` |
| Read-only validation, no execution of tool text, no network dependency | `test_cli_never_executes_payload_and_validation_is_read_only`, `test_import_network_denied_in_fresh_process` |

The concurrency test observes one committed append and one `head_conflict` from two actual processes; a held SQLite write lock yields `store_busy`. The rollback test injects an error after INSERT and before COMMIT; the earlier head remains verified. No actual disk-full, power-loss or process-kill experiment was added for this trace archive. Some aggregate cap cases lower constants in tests to exercise boundaries without generating large archives; actual 100-event/1-MiB input/UTF-8 boundaries and physical oversized-file rejection are tested separately.

## Historical verification

Both before and after new implementation, existing verifier functions passed: P2A `verify_freeze`, P2B `audit` plus independent rescoring of both stored runs, P2D-O `audit` plus both stored smoke checks, P2D-W `catalog`, and P2E-0 `load`. No historical campaign was rerun or regenerated.

| Artifact | Verified identity |
| --- | --- |
| P2A protocol | `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33` |
| P2B registration | `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055` |
| Each P2B stored result | `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`; 128 rows, 5 verified files, independent rescore true, 256 timing samples |
| P2D-O registration | `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b` |
| Each P2D-O stored smoke | `a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529`; 4 cases, 2 verified files |
| P2D-W registration | `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d`; 3 pilots |
| P2E-0 registration | `94091ebc328d03d5eae6fdbdc67303eef25925e9e232eeadda4b9746e614bfb9`; p2e0-1 |

P2C/P2D-R/P2E-1 documentary evidence has no separate executable lock; inventoried bytes and Git history are preserved. Historical local artifact availability still limits reproduction from a public clone. Final structural/preservation command:

```sh
python3 .local/p2e2-20261124/check_final.py
```

Observed: **PASS — 212 preserved files; 127 repository/planned files; 290 local links; 7 new deliverables; 3 status edits; AST/fences/whitespace/narrow credential scan/ignore checks.** The 212 are the 215 inventoried originals excluding the three intentionally updated status documents. Existing tests, runtime, benchmark definitions/results and prior reports all retain their original bytes. The narrow scan is not proof that arbitrary future imports contain no sensitive information. Local test logs, inventories and helpers stay ignored, and no original session data was created or published.

## Unresolved evidence and next authorization

No authentic approved session export was available; no attempt was made to scrape one. Original time/order, actual working-tree snapshots, requirements/decision history, legitimate source inventories and real formation/search/token/cost measurements are required for an authentic trace review. Hashes detect tested changes, not omission, honest labeling or authentic authorship. A rehashed fabricated history can validate; a deleted suffix needs a separately trusted head to detect it. Redaction may remove a necessary fact and must remain visible as a limitation, not an invented replacement.

Privacy controls rely on explicit review and trusted local operation. There is no automatic comprehensive redactor, encrypted store, secure-erasure guarantee, hostile-filesystem race protection, hard RSS cap or independent scientific review. Complete-model costs and information equality remain prospective. Passing parser/storage tests does not prove source authenticity, successful coding, H1 or H2.

**C — SOURCE ACCESS REQUIRED** is the overall gate; the scoped tooling tests support technical readiness to receive a manually reviewed export. Next authorization should identify specific permitted original session exports and the desired local completeness/provenance review. Do not begin A/B/C/D comparison, new policy development, broader source collection or model/API experiments without a separately reviewed design, source permissions, safe execution boundary and explicit budgets. Stop after P2E-2.
