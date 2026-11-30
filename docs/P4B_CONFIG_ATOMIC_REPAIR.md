# P4B-CONFIG-ATOMIC — configuration write-failure repair

2026-11-30, Australia/Perth. **PASS within the tested synchronous failure scope on trusted ordinary local paths.** The demonstrated partial append is repaired. All **318 existing tests remain unchanged and passing**; **25 new tests** bring the full offline total to **343**. No memory, retrieval, checkpoint, MCP protocol or setup-CLI redesign; no live-agent comparison, packaging, release or push.

## Baseline and boundaries

Clean branch `research/episodic-memory-p2e`, initial/latest local commit **`e33cc441b6fc0fc88c477e480a9592c1ab74f121`** (`docs: prepare memory lifecycle and code-maintenance evaluation`). The final SHA is returned after the single local repair commit; it cannot be embedded in its own contents. Read AGENTS, README, [P4B-PREP](P4B_PREP_MEMORY_LIFECYCLE.md), `configure()` and its CLI caller, all ten existing configuration tests and related adapter tests. Public `memory_status`/`memory_search("config")` provided read-only context; current source and instructions remained authoritative.

Observed environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64. Baseline: **318 tests in 19.892 s, OK**, zero failures/errors/skips and network audit attempts 0. Historical verification exactly matched P4B-PREP before changes. All 148 original tracked files were hashed. Real configuration bytes and both the database file and logical database contents were hashed privately before reproduction.

Changed versioned paths only:

- `src/episodic_memory_codex/__init__.py`: configuration staging/publication and a configuration-only signature helper, plus standard-library imports.
- `tests/test_codex_config_atomic.py`: 25 new public-interface regression tests; all old tests untouched.
- `README.md`: minimal current status, evidence row and configuration-safety update.
- This report.

All reproductions use disposable project directories inside this repository. No existing project setup or database is modified. **No completion memory write/checkpoint is made:** the current explicit unchanged-database requirement takes precedence over the general AGENTS completion-checkpoint workflow. The committed report supplies the continuation evidence; old checkpoints are not reconciled or bypassed.

## Defect and red evidence

The old implementation validated `original + table`, opened the actual destination with `r+` (or `x` for a missing file), then appended. A write, flush or close error could expose an incomplete file even though the intended TOML had validated. Parsing before an in-place write does not make the write atomic.

Before any production source edit, a trusted child used the P4B-PREP reproduction: create a valid existing config, set POSIX `RLIMIT_FSIZE` to original length plus ten bytes, ignore `SIGXFSZ`, call public `configure()`. Observed exact bytes:

```python
original = b'model = "example"\n'
result   = b'model = "example"\n\n[mcp_serv'
# OSError, errno 27 (EFBIG); original equality false; TOML invalid.
```

The initial **17 new tests failed with 20 failure entries in 0.051 s**; subcases account for failures exceeding test methods. A confirmed red rerun gave the same counts. Source-inventory checks at the red boundary showed all 148 original files unchanged. Controlled partial-write/flush/close tests and the actual OS-limit regression fail on preservation, while publication-specific tests also fail because the original code lacks staged publication.

The first green repair passed 27 focused tests (ten original plus seventeen new). Seven further adversarial tests were then added. One exposed a short successful write return: the first repair draft did not check the byte count. That **24-test run failed two short-write subcases** before the byte-count check was added. Final review added a read-only duplicate-entry test: the first draft checked write access too early, changing the original error precedence. That 25-test run had one error. Restoring parse/duplicate validation before the write-permission preflight preserves the prior rejection contract. All final runs pass. These are retained red/green engineering observations, not agent-comparison outcomes.

One local reproduction launcher initially omitted `PYTHONPATH=src` and failed before exercising the operation; it was corrected before source edits. An exploratory search referenced a nonexistent compatibility-test filename and was corrected using the actual file inventory. Neither was a product or baseline-test failure.

## Repair contract and implementation

The public `configure(root, launcher)` interface and generated MCP table remain unchanged. Duplicate setup continues to raise `InvalidInput` without modifying the existing entry: idempotence here means stable rejection/preservation, not returning success on a repeat.

1. Keep ordinary-path, symlink and hardlink checks. For an existing config, read exact bytes through `rb`; never write through the original handle. Capture inode/device, mode, owner/group, size and nanosecond modification/change times. Detect changes during the read. The later permission preflight explicitly rejects a file with no write bits.
2. Parse UTF-8 TOML, enforce the existing duplicate-entry rule, append the same generated table to the original byte sequence, and validate the complete candidate. Unicode and CRLF prefix bytes remain unchanged. After validation, open `r+b` only as a write-permission preflight and verify identity again; do not write. This retains the old validation-before-write-denial order.
3. Create an exclusive unpredictable sibling using `tempfile.mkstemp`, initially mode 0600. Retain an existing file's POSIX owner/group and mode; failure to apply metadata aborts publication. New configs remain mode 0600 (a more restrictive creation mode than the previous umask-based text open).
4. Write the full candidate, check the returned byte count, flush, request `fsync` on the staged file and close successfully. Any tested failure before publication removes the staging path and leaves the destination unchanged. Descriptor-construction failure also closes the descriptor.
5. Recheck ordinary paths and directory identity. For an existing target, compare current identity/metadata and bytes against the captured original. If they changed, reject without overwriting the concurrent writer's content. This check is not an atomic compare-and-swap.
6. Existing target: publish using same-directory `os.replace`, then perform no fallible cleanup operation. Missing target: use `os.link` for exclusive publication, then unlink the staging name. A destination created by another writer is never overwritten by that link operation. No unsafe in-place fallback is used if the filesystem rejects publication.

The tests invoke public `configure()` and the existing CLI `main()`. Fault injection uses real partial stream writes before raising, plus controlled OS-operation failures; it does not merely return a canned success. One real subprocess retains the original file-size-limit scenario. An additional post-repair repetition of the exact original reproducer still raises EFBIG but now leaves exactly `b'model = "example"\n'`, with original equality true and valid TOML. CLI failure returns 2, prints only `AdapterFailure` to stderr and emits no success JSON. Setup already initializes its disposable memory store before configuring; this repair is **not** a transaction spanning config and database initialization.

## Failure-mode coverage

New IDs below refer to `AtomicConfigureTests` in `tests/test_codex_config_atomic.py`; original IDs refer to unchanged `ConfigureTests`.

| Requirement / failure | Observed test coverage |
| --- | --- |
| Nonempty/empty/missing success, correct MCP content | Original `test_configures_existing_empty_file`, `test_creates_missing_config`, `test_preserves_original_byte_prefix_and_unrelated_settings`; new mode/owner and private-file tests |
| Duplicate/repeat setup preserves bytes | Original preexisting-entry/repeat tests; new `test_missing_file_is_private_and_repeat_rejected_unchanged` and `test_read_only_duplicate_rejected_before_write_permission_check` |
| Partial write, empty/nonempty/missing | `test_partial_write_failure_preserves_existing_empty_and_missing`; asserts ENOSPC, unchanged/absent target and exact directory contents |
| Flush / close / short write | `test_flush_failure_preserves_existing_empty_and_missing`, `test_close_failure_preserves_existing_and_missing`, `test_short_write_is_rejected_without_publication` |
| File synchronization failure | `test_fsync_failure_preserves_existing_and_missing` |
| Rename/replace I/O and permission failures | `test_replace_failure_preserves_original_and_cleans_stage`, `test_replace_permission_failure_preserves_original` |
| Missing-target publication failure | `test_missing_publication_failure_leaves_no_file` |
| Permission/descriptor preparation | Original `test_write_open_denial_preserves_config`; new `test_temp_creation_permission_failure`, `test_read_only_existing_is_not_replaced`, `test_stage_mode_permission_failure_preserves_original`, `test_fdopen_failure_cleans_stage_and_closes_descriptor` |
| Mode, owner and byte preservation | `test_mode_and_owner_preserved` (0600/0640, same UID/GID, UTF-8/CRLF); new config mode 0600 |
| Invalid TOML / duplicate headings / incompatible table | Original `test_rejects_invalid_toml`, `test_rejects_valid_toml_that_cannot_accept_server_table` |
| Symlink directory/file, hardlinks, non-file target | Original symlink tests; new `test_hardlink_and_directory_target_rejected` and concurrent symlink test |
| Detectable concurrent changes | `test_detects_concurrent_content_change_before_publication`, `test_detects_same_bytes_replacement_before_publication`, `test_detects_concurrent_permission_change`, `test_detects_symlink_replacement_before_publication` |
| Racing creator at missing-target publication | `test_missing_publication_does_not_clobber_racing_creator` inserts a competing file at the link seam and observes `FileExistsError` plus unchanged competing bytes |
| Visibility at publication / old open reader | `test_visible_target_is_old_until_complete_replacement`, `test_successful_replacement_retains_old_open_reader` use the real replacement operation |
| Accurate CLI failure | `test_cli_failure_has_no_success_output` |
| Real OS failure and cleanup | `test_os_file_size_limit_preserves_original_and_removes_partial_stage`: EFBIG in a child, original unchanged, no staging leftovers; supported and executed on this host |

Every tested recoverable failure with a stable writable parent checks cleanup, not just the raised exception. Previously missing files remain absent for pre-publication failures. Concurrent modification tests preserve the other writer's bytes or symlink; they do not restore a stale snapshot over it. Test seam coverage is evidence for these paths, not universal filesystem behavior.

## Distinct guarantees and unresolved limits

| Property | Established scope | What is not established |
| --- | --- | --- |
| Atomic visibility | At the tested publication seam, an existing destination contains old valid bytes before replace and complete valid bytes afterward; an already-open reader retains the old inode. Missing-target link publishes a fully prepared file exclusively | No stress proof over all filesystems/readers; a reader that combines multiple opens may observe different generations |
| Error recovery | Tested write/flush/close/short-write/fsync/metadata/create/replace/link failures preserve the existing target or leave an absent target absent, and remove staging files | Cleanup itself may fail if permissions/storage change. After successful missing-file link, failed staging unlink can leave a complete config plus a complete extra staging name; an error propagates, not a false success. No rollback over a possible newer writer is attempted |
| Concurrent-write safety | Detectable content, inode, mode and symlink changes before final checks are rejected; exclusive missing-file publication does not clobber a racing creator | Existing-target check and replace are not atomic together. A writer after the final check can be overwritten. No locks, multi-writer serialization or hostile directory/path-replacement guarantee |
| Process-crash behavior | Staging avoids intentionally writing a partial destination before publication | No process-kill campaign was run. Termination can leave staging files; the tool has no automatic orphan cleanup or exactly-once completion receipt |
| Power-loss durability | `fsync` is requested on the staged file before publication | No directory fsync, platform full-sync guarantee or power-loss/OS-crash testing. Atomic visibility is not durable commit proof |
| Permissions/metadata | POSIX modes 0600/0640 and existing same UID/GID tested; original write-open denial preserved; new-file mode 0600 | Changed-owner `fchown` branch not exercised with alternate accounts. ACLs, xattrs, special filesystem flags and metadata inheritance are not preserved/certified. Scope excludes configurations relying on those mechanisms; do not infer equivalent ACL policy from mode bits |
| Portability | Observed Python/macOS environment and local filesystem; stdlib only | No Windows/network filesystem or broader Python/platform qualification. Unsupported link/replace operations fail instead of falling back to an unsafe append |

An existing config can previously have been writable even if its directory was not; sibling publication now additionally needs directory creation/replacement permissions. Such operations fail without an in-place fallback. Source snapshots and final checks do not form an atomic filesystem snapshot. Whole-config reads remain as before; no new config size limit or setup-subsystem redesign is introduced. Low-level direct callers receive exceptions; the CLI retains its existing payload-free failure output.

## Exact verification

Private receipts: `.local/p4b-config-atomic-20261130/`. Commands actually run:

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p4b-config-atomic-20261130/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4b-config-atomic-20261130/baseline-history.log
cmp .local/p4b-prep-20261130/final-history.log .local/p4b-config-atomic-20261130/baseline-history.log
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_config_atomic.py' -v
PYTHONPATH=src python3 -W error::ResourceWarning -m unittest discover -s tests -p 'test_codex_config*.py' -v
PYTHONPATH=src python3 -W error::ResourceWarning -m unittest discover -s tests -p 'test_codex*.py' -v
PYTHONPATH=src python3 tests/run_offline.py > .local/p4b-config-atomic-20261130/final-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4b-config-atomic-20261130/final-history.log
cmp .local/p4b-config-atomic-20261130/baseline-history.log .local/p4b-config-atomic-20261130/final-history.log
PYTHONPATH=src python3 tests/run_offline.py > .local/p4b-config-atomic-20261130/final-regression-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4b-config-atomic-20261130/confirmed-history.log
cmp .local/p4b-config-atomic-20261130/baseline-history.log .local/p4b-config-atomic-20261130/confirmed-history.log
PYTHONPATH=src python3 .local/p4b-config-atomic-20261130/final_checks.py
python3 -m compileall -q src tests
git diff --check
```

| Run | Observed result |
| --- | --- |
| Baseline full suite | 318 tests, 19.892 s, OK |
| Initial/confirmed red against unchanged original source | 17 tests, 0.051 s each, 20 failure entries each |
| Initial repair focused green | 27 tests, 0.061 s, OK |
| Added short-write red | 24 tests, 0.060 s, two failed subcases |
| First expanded focused green | 34 tests, 0.065 s, OK |
| Validation-order red | 25 tests, 0.064 s, one error |
| Final focused configuration, ResourceWarning promoted to error | **35 tests, 0.073 s, OK** |
| First expanded adapter / full runs | 102 tests, 6.925 s; 342 tests, 19.942 s; both OK |
| Final all Codex adapter tests, ResourceWarning promoted to error | **103 tests, 6.993 s, OK** |
| Final complete offline | **343 tests, 20.220 s, OK; network audit attempts 0** |
| Historical verifier / exact comparison | Exit 0; matches baseline and P4B-PREP |
| Syntax / whitespace | `compileall` and `git diff --check` exit 0 |

All final test runs have zero failures/errors/skips. The OS-limit case was executed, not skipped. Existing 318-test files are byte-identical to baseline. Full historical verification includes P2A/P2B/P2D-O/P2D-W/P2E-0 registrations, independently rescored stored P2B results and P2D-O smokes. Final private-state checks confirm real configuration bytes and both the physical database file and logical dump are identical to baseline; database integrity passes. P4A **42/42** and P4B-PREP **27/27** manifest entries match. All **146 other original tracked files** are unchanged. An AST comparison confirms every unrelated adapter definition/constant is unchanged. **55 local documentation links**, Markdown/whitespace checks, preserved README historical rows/API examples and a narrow credential-literal scan pass; the latter is not comprehensive secret detection. Ignored data remains outside staging. Private receipts are intentionally not published; hashes establish identity, not independently reviewed authenticity.

The ignored completion manifest covers **21 local receipt files**, SHA-256 `0df0026e87dc7dd1d397b44ae3af9b392e2dbf4a8aad322748c0571b45849ed6`. It excludes itself and later commit receipts. Real databases, configuration, logs and existing Python caches are intentionally unstaged.

## Outcome and next authorization

Developer setup no longer exposes the reproduced in-place partial append during the tested synchronous failures. The repair's boundary is explicit: trusted ordinary local files, basic POSIX metadata and recoverable errors with functioning cleanup. Broader concurrency, advanced metadata, orphan cleanup and crash durability remain distinct engineering questions.

**Recommend review of this bounded contract before a future evaluation.** This defect is now completed engineering work and must not be reused as a supposedly unresolved prospective coding task. Any memory-efficiency comparison needs a new genuine unresolved task, identical source/settings, strong repository/report controls, formation/update accounting, a trusted oracle and fresh explicit budgets/authorization. This repair supplies no memory-benefit or superiority evidence.

One reviewed local commit includes only the four authorized paths. No push, release, model/API experiment or next phase. Stop after P4B-CONFIG-ATOMIC.
