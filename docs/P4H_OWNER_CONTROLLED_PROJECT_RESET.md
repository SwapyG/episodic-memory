# P4H — explicit owner-controlled project memory reset

2026-12-03, Australia/Perth. **PASS within the tested trusted-local-filesystem, cooperatively quiescent, checkpointed-store scope. P4E recommendation 3 is satisfied in that scope.** A separate owner maintenance CLI previews the exact active artifacts and requires target-bound confirmation before removing them. All **416 unchanged P4G tests plus 22 new regressions pass: 438 total**, with zero failures, errors, skips or network audit attempts. Reset is not secure erasure, human authentication or universally safe against uncooperative processes.

No original-store reset, record update or administrative checkpoint occurred. No push, release, private-alpha launch, model experiment or automatic next phase is authorized.

## Actual baseline and preserved pre-existing work

Branch `research/episodic-memory-p2e`; starting HEAD and reviewed P4G commit **`045376ab15322ae78bd68daef6ea6f1fb1f7b4fb`**, `feat(adapter): add bounded read-only memory inventory and inspection`. The baseline suite passed **416 tests in 23.869 s**, with zero failures/errors/skips/network audit attempts. Inventoried 164 tracked files and original configuration/database state before implementation.

The working tree was **not clean**: `docs/P4G_MEMORY_INVENTORY_AND_INSPECTION.md` already had table alignment and JSON example formatting edits. Its initial bytes and diff were recorded locally and preserved; it is excluded from the P4H commit. The final working tree therefore retains that pre-existing modification. No unrelated changes were reset or silently included.

Read AGENTS, README, [P4E](P4E_MEMORY_USABILITY_GATE.md), [P4F](P4F_MEMORY_FRESHNESS.md), [P4G](P4G_MEMORY_INVENTORY_AND_INSPECTION.md), [P3A interfaces](P3A_WORKING_INTEGRATION.md), relevant [configuration](P4B_CONFIG_ATOMIC_REPAIR.md), [transport](P4D_REQUEST_ID_REPAIR.md) and [checkpoint](P3B_LEGACY_COMPATIBILITY.md) reports, and actual path, identity, SQLite, adapter, launcher and test code. Frozen contracts and historical research remain unchanged.

Observed environment: Python 3.14.5, SQLite 3.53.4 with FTS5, macOS 27.0.1 arm64. Original MCP status reported healthy schema 3 / FTS5 at the starting HEAD; search for `reset` returned no records. That running process still returned pre-P4F response shapes. Its exact loaded revision/PID was not exposed by these calls; no original-project process was killed or restarted. Fresh fixture STDIO processes loaded the current source during tests. Other platforms/filesystems were not qualified by this run.

## Problem, scope and threat model

Supersession preserves old text and source events. Deleting only the main SQLite file manually can leave sidecars, and neither action deletes backups, transcripts or recoverable storage remnants. There was no supported whole-store retirement workflow or cooperative maintenance exclusion.

The supported operator is an OS user controlling a trusted project directory and able to stop its users. The selected project root and storage directories must be owned by the effective UID and not group/world writable. Artifact files must be ordinary, singly linked, same-owner files. Parent components must be nonsymlink directories. ACLs, administrative privileges, malicious same-user path manipulation, unusual mounts, network filesystem lock semantics and all uncooperative readers are not independently authenticated or universally controlled.

The owner must attest that adapters/raw connections are stopped and paths will not be concurrently manipulated. No process is automatically terminated. Tokens prevent accidental cross-target confirmation; they do not distinguish a human from another program running with the same filesystem privileges. An agent with arbitrary authorized shell access has those OS privileges too; this is not a new authentication boundary.

The design was recorded before tests/source in local `design-before-implementation.md`. It deliberately refuses stores needing recovery rather than implementing a WAL replay engine, invoking writable recovery during preview, adding a migration or broadening the storage architecture.

## Exact maintenance interface

The source-tree command is [scripts/codex_memory_reset.py](../scripts/codex_memory_reset.py). It is separate from MCP; there is **no `memory_reset` tool** and no automatic invocation from setup, search, inventory, checkpoints or server startup.

```sh
# Disposable fixture example only; never substitute this repository's original store.
python3 scripts/codex_memory_reset.py --root .local/p4h-20261203/workflow-project-2
# After stopping all fixture users, reviewing a fresh preview and copying its token:
python3 scripts/codex_memory_reset.py --root .local/p4h-20261203/workflow-project-2 --confirm <TOKEN_FROM_THIS_PREVIEW> --quiescent
# Reinitialization is separate, only after a completed reset and owner review:
python3 scripts/codex_memory.py setup --root .local/p4h-20261203/workflow-project-2
```

The token notation is a placeholder, not executable shell syntax to copy unchanged. The retained demonstration directory currently contains a new synthetic record, so the example does not authorize rerunning destructive work there automatically.

`--root` is required. Omitting `--confirm` always previews; `--quiescent` alone cannot trigger deletion. Execution requires a 64-character lowercase hexadecimal confirmation and `--quiescent`. No arbitrary database/deletion path, recursive flag, wildcard or backup-removal option exists.

The existing `Adapter` derives canonical absolute project identity (`codex:` plus the root-path SHA-256) and the fixed `.local/episodic-memory/memory.db` location. The config is not reinterpreted as permission to delete other paths. Preview returns the project identity, fixed relative database path, exact existing artifact names, sizes and SHA-256 values. It exposes no record wording, source payload or absolute private path.

Confirmation is the SHA-256 of a versioned representation containing the selected project, anchored directory identities/ownership/modes, and each artifact's device/inode, mode, owner/group, link count, size, modification/change times and content hash. It is recomputed at execution. Another project, replaced file, changed content, changed directory or changed artifact set invalidates it. Tokens are not signed, secret or persistent authorization grants. They carry no claim about secure erasure.

## Supported store layouts and allowed targets

Only these literal basenames under the validated `.local/episodic-memory` directory can be removed, in this order when present:

1. `memory.db-wal`
2. `memory.db-shm`
3. `memory.db-journal`
4. `memory.db`

The main file must be an initialized schema-3 store containing **exactly the selected project**. Foreign or multiple-project stores are refused, even if located at the selected filename. A pristine/unsupported/corrupt database is not silently initialized, upgraded or repaired.

WAL must be absent or **empty**. SHM is accepted only alongside an empty WAL, with a bounded SQLite-compatible size (at least 32 KiB, a multiple of 32 KiB). A rollback journal must be absent, empty, or have a zeroed inactive 28-byte header. Nonempty WAL, hot/ambiguous journals and orphan sidecars are refused for separate owner investigation. This is not support for resetting an arbitrary crash-recovery state. The sidecar namespace/shape and target identities are checked; content provenance of arbitrary files deliberately placed under those exact names is not authenticated.

Tests use actual SQLite subprocesses to leave a checkpointed empty WAL/SHM pair and a cold persistent journal. Those supported sidecars are removed successfully. Nonempty WAL/hot-journal refusal is intentional; no automatic checkpoint, recovery or forced cleanup follows.

Each artifact is capped at 64 MiB; only four names are considered. Hashing reads bounded chunks. Main-store validation uses `mode=ro&immutable=1` after the inactive-sidecar checks, so preview does not create or rewrite sidecars, initialize a database or invoke setup. The existing exact schema/ownership checks are reused with a coarse five-million-instruction SQLite progress allowance. Immutable validation is appropriate only for the explicitly quiescent/checkpointed scope; it is not a way to read live WAL state safely.

Configuration, source files, Git files, directories, unrelated stores, reports, research receipts, backups and exports are excluded. There is no directory-wide deletion. After success the directories/configuration remain, while explicit ordinary setup can create a new empty store.

## Filesystem and concurrency protections

The implementation opens directory components with `O_DIRECTORY`/`O_NOFOLLOW`, retains directory descriptors, opens artifacts without following symlinks, and compares descriptors with their names. It refuses directories, FIFOs, hardlinks, symlinks, traversal, changed identities and unsafe selected-directory permissions. Before each unlink it revalidates the chain, owner/mode constraints and the remaining artifact identities. Unlink is relative to the held storage-directory FD and constrained to the four-name whitelist. The confirmed set is checked absent before reporting completion.

Portable Python does not offer unlink conditional on a particular inode. An uncooperative same-user actor can still change a path in the final check/unlink gap. Directory descriptors and repeated validation reduce detectable substitution hazards; they do not eliminate that gap, authenticate the operator, pin a filesystem snapshot or make deletion universally race-free. This is why trusted paths and owner quiescence remain explicit preconditions.

Narrow cooperative integration was necessary and authorized by the phase's safety requirement:

| Participant | Exclusion behavior |
| --- | --- |
| Adapter connections | Shared nonblocking `flock` on the existing project-root directory, held until the actual SQLite connection closes; a failed close retains the lease |
| Adapter setup | Shared lease across directory/database creation and initialization |
| Configured source-tree STDIO launcher | Shared lease for the entire server lifetime, including idle periods |
| Owner preview/reset | Exclusive nonblocking lease for the whole maintenance operation |

No lockfile, schema field, service or process registry is added. Separate-process tests establish actual directory-lock conflicts and demonstrate that an executing reset excludes another confirmed reset, setup and new adapter reads. Existing adapter operations return the existing `StorageBusy` type during maintenance. Outside that conflict, their data contracts remain unchanged.

The reset also probes a nonblocking whole-main-file POSIX byte-range lock to refuse detected foreign-process SQLite locks. Immutable SQLite validation can close another descriptor for that inode and thereby release process-associated locks; the probe is reacquired afterward and retained through deletion. A successful probe is **not proof** that all readers stopped. Same-process raw SQLite, older adapters, raw core users, idle direct `python -m`/embedded servers without a lifetime lease, non-SQLite readers and late uncooperative arrivals are not fully detected. Direct current `Adapter` calls still acquire connection leases even when their enclosing server lacks a lifetime lease. The owner must stop all such users independently.

The frozen transport module remains byte-identical. The source launcher wraps its existing `main` for the server lease; no request-ID parsing, protocol messages or seven tool declarations change. Platforms lacking required POSIX locks/no-follow/directory-relative unlink support fail closed rather than falling back. The optional adapter now depends on these lease primitives; the model-agnostic core remains unchanged. Only the observed local macOS filesystem behavior is qualified here, not Windows, Linux, other BSDs or network mounts.

## Outcomes, partial failure and recovery

All maintenance receipts are versioned JSON with `project_id`, fixed relative `database`, `status`, `attempted`, `removed`, `remaining`, `may_be_incomplete` and an owner `action`; refusals add a payload-free typed `error`. Preview also includes artifact metadata and `confirmation`.

| Status / exit | Meaning |
| --- | --- |
| `preview` / 0 | Eligible target inspected, no removal; token bound to that state |
| `already_absent` / 0 | Main and all three sidecars absent; nothing created; no implicit setup |
| `refused` / 2 | No successful unlink by this invocation; owner review required; malformed/stale confirmation, safety or lock failure can cause this |
| `completed` / 0 | All confirmed artifacts removed and all four names observed absent while the exclusive lease was held |
| `partial_failure` / 3 | At least one authorized unlink succeeded but the operation did not complete; exact removed list retained and remaining names reported where safely observable |

`remaining=null` means it could not be safely assessed, not that nothing remains. `may_be_incomplete=true` follows a partial reset; null on refusal means integrity was not established. Successful preview/completion/absence have false for that field within their stated scope. Diagnostics do not echo raw OS errors, private paths or record content. They preserve the project's typed-error convention, rather than returning unrestricted exception strings.

Multiple unlinks are **not atomic**. Sidecars are removed before the main file, and any partial failure is treated conservatively as possibly incomplete. There is no destructive rollback, recovery from backup, retry around stale confirmation, or automatic reinitialization. Stop all users, inspect the receipt and retained files/backups, and obtain explicit owner review before further maintenance. A new preview may refuse an incomplete/orphan layout; that refusal is not automatically bypassed. A stale token after an already completed reset is rejected; a fresh preview reports absence. Setup failure afterward is a separate setup failure and cannot retroactively turn a completed reset into restoration of old memories.

Success means path absence at the verification point. A later explicit setup can recreate the path. No fsync/crash/power-loss durability guarantee is established for the unlink sequence.

## Disposable end-to-end evidence

The completed workflow used only `.local/p4h-20261203/workflow-project-2`, with reviewed synthetic requirements. Existing public setup/STDIO operations created an initial assertion, explicitly superseded it, saved a fixture checkpoint, inventoried both records and inspected the superseded predecessor. The fixture server then exited and all fixture connections were explicitly closed. A separate SQLite backup was retained outside the deletion namespace.

Preview changed no active artifact bytes or logical data. Target-bound confirmation completed reset; all four possible active artifact names were absent. Source, config, a synthetic research receipt and the backup were unchanged. Ordinary public setup then created a new store; a fresh STDIO process verified health, empty/exhausted inventory, missing old record/checkpoint state and successful new reviewed record formation.

| Observation | Actual result |
| --- | --- |
| Backup retained after reset | 2 source events, 2 records, 1 supersession, 1 checkpoint |
| New store before new formation | 0 events, 0 records, 0 supersessions, 0 checkpoints |
| Old known-ID inspection / old task resume | Both fail with existing `InvalidInput` behavior; old task episode is absent |
| Backup logical SHA-256 | `415af137a8cf21e7d61af270e862b7d30a60ab919423b7837552fb3d3898adea` |
| New formation | `new-requirement` is stored and exactly inspectable |
| Public CLI elapsed observations | Initial setup 43.633 ms; preview 50.913 ms; confirmed reset 50.780 ms; separate setup 43.011 ms |

These are individual local subprocess observations including launch overhead, not general performance, token/cost savings or agent-success evidence.

The first demonstration attempt was correctly refused: its own ordinary read-only SQLite logical-dump check, performed **after preview**, created WAL/SHM artifacts and changed the confirmed set. No deletion occurred. The helper was corrected to use immutable inspection of the stopped/checkpointed fixture, and the completed demonstration used a fresh directory. The first fixture/diagnostic remains local; it was not silently overwritten or forcibly reset.

## Acceptance tests and failed attempts

New tests are in [OwnerResetTests](../tests/test_codex_reset.py). All destructive work and process termination in these tests use disposable fixtures/workers; the feature itself never kills a process.

| Categories | Test methods / evidence |
| --- | --- |
| A / B | `test_preview_is_non_destructive_and_bound_to_project_and_store`; `test_confirmation_wrong_missing_quiescence_and_wrong_project` |
| C / D / K / L | `test_populated_reset_preserves_other_project_config_sources_and_backup`; `test_valid_empty_wal_and_shm_are_removed_after_actual_process_exit`; `test_cold_persistent_journal_is_removed` |
| Unsafe/recovery layouts | `test_nonempty_wal_hot_journal_and_orphan_sidecars_refused`; `test_multiple_projects_in_one_database_are_not_deleted`; `test_corrupt_store_refuses_without_payload_or_deletion` |
| E | `test_symlinks_hardlinks_directories_and_fifo_refused`; `test_symlinked_parent_unsafe_directory_and_traversal_refused`; `test_sidecar_symlink_and_hardlink_refused` |
| F | `test_cooperative_connection_and_server_refuse_reset`; `test_separate_process_connection_and_sqlite_reader_conflicts`; `test_maintenance_lease_excludes_reset_setup_and_readers_in_other_process`; `test_two_actual_reset_attempts_are_excluded_until_first_completes`; `test_failed_connection_close_retains_lease_until_successful_close` |
| G | `test_changed_store_and_parent_identity_reject_old_confirmation`; `test_substitution_before_unlink_preserves_substituted_file`; `test_directory_permissions_changed_before_unlink_are_rejected` |
| H | `test_failure_before_first_and_after_one_removal_are_accurate`; first-removal refusal and partial failure identify attempted/removed/remaining without private error text |
| I / J | `test_absent_repeated_reset_never_creates_database`; `test_cli_default_preview_confirm_reset_explicit_setup_and_fresh_stdio` |
| M | Unchanged P4F/P4G, FTS, checkpoint, configuration and request-ID suites; seven original tool declarations and P4F scope helper structurally compared with baseline |
| N | Original database/configuration hashes and integrity checks; all historical registrations, rescoring and private manifests verified separately |

Test-first evidence and actual corrections:

- Initial 18-test red run: 2 failures, 16 errors in 1.094 s; maintenance/coordination interfaces were absent.
- First implementation: 16 passed, 1 failure, 1 error in 1.400 s. A backup test used SQLite context managers without closing their connections, leaving sidecars; it was corrected to close explicitly before resetting. An overly broad `os.unlink` mock also changed capability detection; a narrow whitelist-enforcing unlink seam now permits meaningful removal-failure injection.
- Review added payload-free corrupt-store rejection and lease retention after failed connection close; the 20-test run passed in 1.480 s. A real overlapping-reset test brought the next run to 21 passed in 1.532 s.
- A newly specified directory-permission race test then failed against the implementation: after the directory became writable by others, reset still completed. Owner/mode checks are now repeated before unlink and directory ownership/modes participate in confirmation. The corrected final **22-test run passed in 1.590 s**. The failing test and earlier logs are retained; no acceptance was claimed while it failed.

## Verification commands and results

Executed from the repository root; local diagnostics are under ignored `.local/p4h-20261203/`.

```sh
git status --short --untracked-files=all
git log -1 --format='%H %s'
PYTHONPATH=src python3 tests/run_offline.py > .local/p4h-20261203/baseline-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_reset.py -v > .local/p4h-20261203/red-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_reset.py -v > .local/p4h-20261203/first-implementation-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_reset.py -k directory_permissions -v > .local/p4h-20261203/directory-race-red.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_reset.py -v > .local/p4h-20261203/targeted-reviewed-tests.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex*.py' -v > .local/p4h-20261203/adapter-reviewed-tests.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p4h-20261203/full-reviewed-tests.log 2>&1
PYTHONPATH=src python3 .local/p4h-20261203/workflow.py > .local/p4h-20261203/workflow-second.log
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4h-20261203/history.log
python3 .local/p4h-20261203/verify_preservation.py > .local/p4h-20261203/preservation.json
python3 -m compileall -q src tests scripts
python3 .local/p4h-20261203/check_docs.py > .local/p4h-20261203/docs-check.json
git diff --check
```

| Final run | Result |
| --- | --- |
| Targeted | 22 passed, 1.590 s; zero failures/errors/skips |
| Adapter / STDIO | 180 passed, 11.875 s; zero failures/errors/skips |
| Full offline | **438 passed**, 26.097 s; zero failures/errors/skips; `Network audit attempts: 0` |
| Historical verifier | Exit 0; byte-identical historical verification/rescoring output |
| Original preservation | Same full logical DB hash and config bytes; integrity OK; zero foreign-key violations |
| Historical private manifests | **1,220 entries** verified, including P4F and P4G evidence |
| Static checks | Compilation and whitespace checks pass; 81 local links resolve; all 22 new tests documented; seven tool declarations and P4F scope helper unchanged |

Compilation, documentation links, whitespace and exact scoped-diff checks are recorded with the final local completion evidence. No dependency installation, network/model experiment or original maintenance demonstration occurred.

## Exact changed paths and preservation

P4H changes only [adapter integration](../src/episodic_memory_codex/__init__.py), [cooperative leases](../src/episodic_memory_codex/coordination.py), [reset implementation](../src/episodic_memory_codex/reset.py), [existing source launcher](../scripts/codex_memory.py), [owner launcher](../scripts/codex_memory_reset.py), [22 tests](../tests/test_codex_reset.py), [README](../README.md), and this report. The pre-existing P4G report formatting edit remains unstaged and uncommitted by this phase.

All 36 original files under `tests/` are unchanged. Frozen core/transport/contracts, P4G inspection implementation and seven existing tool declarations are preserved. Original config SHA-256 remains **`484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`**. Original schema-3 database retains 10 records (3 active, 7 superseded), integrity `ok`, no foreign-key violations, and full logical-dump SHA-256 **`37d6ce422319c315e0774e7f6ff9f655b4867bb5e56be0b64f2e4560edab24d3`**. Preservation is logical for SQLite, not a claim about housekeeping bytes in WAL/SHM.

Private manifest counts: P4A 42; P4B-PREP 27; configuration repair 21; P4C qualification 12; predispatch 505; P4C-V2 508; P4D 16; P4E 21; P4F 40; P4G 28. Historical outputs retain P2A registration `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33`, P2B campaign `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055`, and both P2B result hashes `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359` (each 128 independently rescored rows, 5 files and 256 timing samples). Both P2D-O stored smokes, three P2D-W pilots and P2E-0 registration also verify unchanged.

Frozen transport SHA-256 remains `fe3ef143ab3dd878df36834a86e744d76fe9c02da1748392086b7cdae4a6b634`; frozen P4C v2 oracle remains `c4474a2cb7600b5e4cd4bd82378b526594916db2154b88a7de46d6059520a6b7`. Private receipts/fixtures stay ignored, so a clone cannot independently verify unavailable historical raw evidence. The final local commit SHA is returned after commit creation rather than embedded in its own contents.

## Residual data and stopping decision

Deleting the selected active paths does **not** delete independent backups, exports, external tool transcripts, OS snapshots, other retained copies or recoverable physical storage remnants. Open uncooperative file descriptors can also retain access to unlinked data. No overwrite, physical/forensic secure erasure, universal concurrent-reset protection, crash durability or compliance with privacy/data-erasure law is claimed.

Nonempty WAL and recovery-needed stores require separate owner work. Unsupported filesystem primitives fail closed. Older running servers must be stopped/restarted deliberately to obtain the cooperative lifetime protection; merely changing source does not update an existing process. The original project store was intentionally not reset or refreshed.

P4E recommendation 3 is satisfied only within the documented scope and observed tests. All further engineering, platform qualification, deployment, release or experiments require new explicit authorization. **Stop after one reviewed local P4H commit; no push or automatic P4I.**
