# P3B — real-repository memory-guided maintenance

**Final disposition: OFFLINE REPAIR VERIFIED; P3B REAL-REPOSITORY ACCEPTANCE NOT PASSED — LIVE SESSION B BLOCKED.** The client usage limit stopped B before tools or edits. No automatic retry or paid API fallback was attempted. The parent engineer completed the permitted safe offline work. The pre-session task registration below is retained as historical planning evidence.

## Task selection registered before live implementation

2026-11-26, Australia/Perth. Task ID: `p3b-tracked-checkpoint`.
Initial clean branch `research/episodic-memory-p2e`, HEAD and verified P3A commit `b180be0357a0ce82f66a6c81fb3b95fbbdd214ea`.

Selected maintenance task: detect changes to tracked working-tree content when saving/resuming Codex checkpoints, without changing the SQLite runtime or retrieval semantics. P3A explicitly documented HEAD-only compatibility. This is a **REPRODUCIBLE LIMITATION**, not a newly discovered violation of its advertised contract. It matters during actual maintenance: an unchanged commit does not establish that previously checked source or requirements are still the same.

Preflight actual-repository reproduction through STDIO MCP: save task `p3b-preflight` checkpoint `preflight-clean` generation 1; append one newline to tracked README.md; resume succeeds with the unchanged HEAD and saved state. Restore README bytes in a finally block. Only a local diagnostic checkpoint remains. The successful resume cannot detect even that tracked content change. No historical fixture was modified. Evidence is `.local/p3b-20261126/original-behavior.json`.

Prospective acceptance, specified before Session B:

- Clean repository: repeated save/resume succeeds in a fresh adapter process.
- Tracked modification, staged/unstaged change or deletion: a prior incompatible checkpoint is rejected. A checkpoint made while dirty must distinguish two different dirty contents.
- Restored content: returning to the saved tracked state at the same HEAD restores compatibility; a timestamp-only change is insufficient to invalidate it.
- HEAD change: reject a prior checkpoint even if file contents happen to match.
- Legacy checkpoint: do not retroactively assert a working-tree check that was never captured. Define explicit safe reconciliation; preserve the stored generation.
- Missing Git metadata: never present a clean-tree guarantee. Preserve established non-Git API behavior where necessary and document its weaker guarantee; disappearance of Git for a formerly Git-bound checkpoint must fail compatibility.
- Untracked/ignored files: explicitly outside this narrow tracked-content contract, with no scanning of private ignored session exports or databases.
- Resource/error boundaries: bounded work, no file content in errors/tool output, no shell hooks/filters, and no traversal outside the authorized project. Treat unsupported states explicitly.
- Preserve all original 267 tests unchanged, all registered runtime/research bytes, and active retrieval policy. Keep snapshot sampling limitations explicit; do not claim an atomic filesystem snapshot or rollback.

Normal source/Git/notebook access stays available. No evidence is hidden to force memory dependence. Session A will inspect the actual adapter, record only source-grounded continuity decisions, and checkpoint. Session B will retrieve through MCP before edits and validate against repository evidence. A changed engineering policy may supersede a contemporaneous transcription of the documented P3A policy; this is not invented old conversation history.

Baseline: 267 tests passed in 13.952s, zero failures/errors/skips, network attempts 0. Historical P2A–P2E-0 verifiers pass. P2E-1 (4), P2E-2 (7), P2E-3 (4), P3A (10) phase files matched their original commit bytes at preflight. Native Codex configuration is discoverable; actual STDIO lists all five tools, reports healthy schema 3, and finds no existing checkpoint-query memories. Live acceptance and final results are pending.

## Observed implementation and before/after behavior

The selected change is confined to [the Codex adapter](../src/episodic_memory_codex/__init__.py) and [a small compatibility helper](../src/episodic_memory_codex/compatibility.py). `Adapter.fingerprint()` and native record eligibility still use HEAD. Public `CheckpointStore.checkpoint`/`resume` and `checkpoint_types.state_json` are reused; no private runtime hook, schema migration, second database or retrieval change.

New saves wrap continuation state in an adapter-version-1 envelope containing `repository_state` and canonical `caller_state_json`. Encoding the caller state as a bounded string preserves the original caller's supported nesting/node limits. The native checkpoint digest covers this envelope. The adapter's top-level returned `state` remains the caller's exact object; `checkpoint.state_json` exposes the actual stored envelope, with no rewritten integrity hash. Raw-envelope consumers must understand the new representation. Invalid/unknown envelope formats produce typed failures. SHA-256 detects mismatched bytes; it is not authentication or encryption.

For a local ordinary Git directory, sampling covers verified HEAD, staged modes/object IDs, and the union of HEAD/index tracked paths, including staged-deleted files. Raw regular-file bytes, executable state and absence contribute to the digest; timestamps are used only to detect changes during a read. Git metadata is read without hooks/diff/textconv filters. Root-relative no-follow opens reject symlink traversal and hardlinked/nonregular working files. Nothing scans ignored/untracked content. Only a digest enters the database; no working-file contents or filenames appear in tool diagnostics.

| Situation | Previous behavior | New behavior |
| --- | --- | --- |
| Same HEAD, tracked edit | Resume could succeed | `StaleCheckpoint` |
| Two different dirty states | Indistinguishable | Distinct compatibility digests |
| Restore exact bytes and index state at same HEAD | Accepted | Accepted again; timestamp-only touch does not invalidate |
| Staged addition/deletion or executable/index change | HEAD alone did not detect it | Rejected until compatible state is restored or a reviewed new generation is saved |
| New HEAD, unchanged files | Stale | Still stale |
| Legacy Git checkpoint | HEAD-only resume | Fails closed; no retrospective claim that missing tracked-state evidence exists |
| Missing local Git metadata | Weak HEAD/ancestor-HEAD/unborn behavior | New/legacy non-Git continuation is explicitly `tracked_state_verified=false`; a formerly Git-bound snapshot becomes incompatible |
| Untracked/ignored file change | Not checked | Still outside this scoped contract |

Legacy reconciliation is explicit: inspect the saved state/source evidence through existing authorized public APIs, review current source and active record IDs, and append a new checkpoint ID at the observed generation. Do not delete history, silently upgrade or assert compatibility. A checkpoint referencing a now-superseded record remains ineligible. Committing or staging changes also changes the bound state, so a post-commit checkpoint requires a new generation. Restart the MCP process after editing adapter code; an already-running server retains its loaded implementation.

Bounds: 4,096 tracked paths, 2 MiB per Git metadata response, 8 MiB per file, 32 MiB aggregate file reads, five seconds checked across sampling/Git subprocesses. Limit exhaustion fails closed. Limits are adapter safety constants, not additional database schema fields. Local regular-file reads still rely on filesystem responsiveness; the deadline is not a hard real-time guarantee against a hung OS call. Unborn Git repositories, linked worktrees (`.git` files), gitlinks, symlink entries and unmerged indexes are unsupported. Git internals are trusted local repository metadata, not a hostile `.git` sandbox. Repeated metadata/stat checks detect some concurrent mutation, not every race: this is **not an atomic filesystem snapshot**, rollback, or guarantee against changes after sampling.

## Real session and memory evidence

The installed CLI remained `codex-cli 0.169.0-alpha.11.1`; `codex mcp get episodic_memory --json` found the actual project-local STDIO entry. It emitted a sandbox PATH-alias warning. Live runs used the same reviewed entry through explicit per-process configuration and scoped approval of the three memory write-capable tools. The client warned that untrusted project-local configuration was disabled; explicit process configuration nevertheless enabled A's actual MCP calls. No global trust/settings change was made. All five tools were listed by an actual STDIO client and exercised by Session A.

| Session | Observable evidence | Outcome |
| --- | --- | --- |
| A, planning | PID 94838; thread `01a2167c-8002-76e2-af68-e907fbe2b71e`; 85.337 s; five successful repository/Git command groups | Exit 0; eight successful MCP calls; no source edits |
| B, fresh implementation attempt | PID 95743; thread `01a2167e-c2cd-7d42-bf32-c3f02cdfbfe4`; 3.378 s | Exit 1: authenticated client reported “You’ve hit your usage limit.” Zero tool calls, edits or returned usage counters |

A's actual MCP sequence: `memory_status`, `memory_search`, `memory_record`, `memory_supersede`, `memory_record`, `memory_search`, `memory_search`, `memory_checkpoint`. No fake tool output or copied memory answer was substituted for B. B's prompt contained the task identifier, normal implementation instructions and the parent review boundary; full ordinary source/Git access was allowed. The client refused the model turn before it could act.

Records and review:

- `p3b-checkpoint-policy-v1`: A recorded an observation explicitly labeled a contemporaneous transcription of P3A's documented HEAD-only policy, with commit/file references. It was not represented as an old conversation.
- `p3b-checkpoint-policy-v2`: A superseded v1 with its planned tracked-state requirement. It proposed a private eligibility-method override. The parent review rejected that implementation detail because public APIs suffice; retrieving memory did not make that plan authoritative.
- `p3b-continuity-constraints`: A recorded the relevant frozen-runtime/test preservation and bounded-read constraints. These remain accessible in repository instructions; they were not hidden to manufacture memory dependence.
- `p3b-checkpoint-policy-v3`: the parent used actual STDIO MCP to supersede v2 with the public-API continuation-envelope correction and the true usage-limit status. Source references identify the report/review. It was active during offline implementation; v1/v2 remained explicitly superseded.

A saved `p3b-planning`, task `p3b-tracked-checkpoint`, generation 1, selecting v2/constraints. After A exited, a separate STDIO process recovered its exact state and two active records before the parent superseded v2. This is **offline process-continuity evidence, not a successful Codex Session B**. After implementation the parent explicitly reconciled to `p3b-offline-reconciliation`, generation 2, selecting v3/constraints and recording the blocked live outcome. The original generation remains stored. Subsequent status/document/index changes appropriately make that snapshot stale; the final local commit can be followed by a reviewed post-commit checkpoint without modifying committed files.

After the 289-test verification, the parent superseded v3 with `p3b-checkpoint-policy-v4` to replace its obsolete pending-implementation status. A real STDIO search returned v4 active and v1/v2/v3 superseded. The final reviewed post-commit checkpoint selects v4/constraints; this is parent-operated tooling, not a substitute Codex session.

Source labels were checked against accessible repository paths/commits where practical. Free-form review/session labels are not machine-verifiable citations. The adapter does not reacquire sources or detect semantic contradiction automatically. Original evidence and the parent's later design correction remain distinguishable through source labels, supersession and event sequence.

## Integration review and failure safety

| Area | Classification | Observation |
| --- | --- | --- |
| A. Discovery | NO ISSUE FOUND in A | Five real MCP capabilities; B blocked before use |
| B. Namespace | DESIGN TRADEOFF | Absolute-path identity; relocation changes scope |
| C. Connections | NO ISSUE FOUND in tested cases | Per-call/thread-confined connections; full schema/integrity costs remain scale-dependent |
| D. Writes | DESIGN TRADEOFF | Source and record are separate transactions; existing interrupted-write/retry regressions pass |
| E. Search | REPRODUCIBLE LIMITATION | Literal `checkpoint` misses active v3 wording; `continuation` returns it. No stemming/semantic retrieval was added |
| F. Provenance | DESIGN TRADEOFF | Attached labels/IDs survive; stale or unverifiable source labels require human/repository checking |
| G. Supersession | NO ISSUE FOUND in tested cases | v1→v2→v3 retained; current search excludes predecessors; private-hook proposal was rejected after review |
| H. Checkpoints | REPRODUCIBLE LIMITATION repaired offline | Versioned tracked-state check and explicit legacy reconciliation; core transaction rules preserved |
| I. Git HEAD | NO ISSUE FOUND in tested cases | HEAD changes and native HEAD-bound record eligibility remain enforced |
| J. Dirty content | REPRODUCIBLE LIMITATION repaired offline | Real-repository before/after probe plus independently specified tests |
| K. Missing/stale memory | NO ISSUE FOUND in tested API cases | Empty result and typed stale failures; B's autonomous fallback behavior NOT TESTED |
| L. Store failure | NO ISSUE FOUND in tested cases | Real store temporarily inaccessible then recovered; corruption tests use disposable stores |
| M. Limits | NO ISSUE FOUND at tested boundaries | Metadata/path/byte/time and original state limits tested; extreme filesystem failures NOT TESTED |
| N. Sensitive content | DESIGN TRADEOFF | Original review/credential guards retained; digest-only compatibility data; no comprehensive DLP claim |
| O. Overhead | MEASURED locally / attribution NOT MEASURED | Timings and bytes below; model-token attribution cannot be inferred |
| P. Concurrent sessions | NO ISSUE FOUND in bounded test | Two actual CLI writers: one generation wins, other returns `GenerationConflict`; general stress behavior NOT TESTED |

Actual-repository STDIO probes after the repair observed: legacy checkpoint rejected; new generation 2 saved and resumed; tracked README edit rejected; exact restoration resumed; stale expected generation returned `GenerationConflict`; missing query returned zero records; v1/v2 history marked superseded; temporarily chmod-inaccessible database returned `StorageFailure`; restored permissions returned healthy status. README bytes and database mode were restored in guarded finally blocks. The actual database was never deliberately corrupted. Existing disposable-store tests cover corruption, missing memory, source integrity, interrupted writes, secret guards and foreign-project references. A semantic stale-source claim is not automatically repaired: callers must validate source evidence. No source disagreement or false memory was concealed by the tests.

## Executable verification and preservation

Independent acceptance tests were written **before** any repair. All four failed against P3A (not previously passing regressions): changed bytes, dirty-to-dirty, legacy evidence and fresh-process stale rejection. Their assertions were unchanged during implementation and now pass. Eighteen additional focused tests cover index/HEAD/mode/deletion, weak non-Git mode, symlink/hardlink/unreadable files, limits, original state depth/Unicode, invalid envelope contents, native record eligibility, a simulated mid-sampling metadata race and actual competing CLI writers.

| Verification | Observed result |
| --- | --- |
| Original preflight suite | 267 passed, 13.952 s; zero failures/errors/skips; network attempts 0 |
| Prospective tests before fix | 4 failed as intended, 0.260 s |
| Original adapter regressions after initial fix | 27 passed, 0.876 s |
| Final new checkpoint tests | 22 passed, 3.856 s |
| Full intermediate suite | 288 passed, 17.176 s |
| Final complete suite | **289 passed, 17.699 s; zero failures/errors/skips; network attempts 0** |

Commands actually executed from the repository root:

```sh
codex --version
codex mcp get episodic_memory --json
PYTHONPATH=src python3 tests/run_offline.py > .local/p3b-20261126/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p3b-20261126/baseline-history.log
python3 .local/p3b-20261126/run_session.py a
python3 .local/p3b-20261126/run_session.py b
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_checkpoint_acceptance.py -v > .local/p3b-20261126/acceptance-before.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_checkpoint*.py' -v > .local/p3b-20261126/checkpoint-tests-final.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p3b-20261126/full-tests-final.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p3b-20261126/final-history.log
python3 -m compileall -q src/episodic_memory_codex tests/test_codex_checkpoint_acceptance.py tests/test_codex_checkpoint_compatibility.py
git diff --check
```

The local session wrapper is a one-off bounded invocation (240 s A, 720 s B), not another production harness. It uses ordinary authenticated `codex exec --ignore-user-config --ignore-rules --ephemeral --json --sandbox workspace-write`, the reviewed project MCP configuration, scoped per-tool write approval and local client logs/state. It does not overwrite receipts or automatically retry. No raw prompts, client metadata, session recordings or this local wrapper are committed.

Historical verification uses the existing public verifier APIs; baseline/final outputs match the registrations and stored results in the [P2E-3 verification table](P2E_3_RESEARCH_DECISION.md). Both P2B runs retain 128 rows, 5 verified files, independently rescored outcomes and 256 timing samples; both P2D-O smokes retain 4 cases/2 files. No campaign was rerun or re-frozen. All original runtime, research and test bytes remain unchanged. Only the intentional P3A adapter source/status documents change; the original P3A implementation/evidence remain available at `b180be0357a0ce82f66a6c81fb3b95fbbdd214ea`. Stored raw artifacts are local, so a checkout alone cannot verify absent historical output files.

Final inline SHA-256 preservation check: **133/137 original tracked files unchanged**, exactly four intentional tracked edits and four new files. All eight changed files passed newline/whitespace and narrow credential-literal checks; Markdown headings/fences and **71 local links** passed. `cmp .local/p3b-20261126/baseline-history.log .local/p3b-20261126/final-history.log`, syntax compilation and `git diff --check` exited 0. `git check-ignore .codex/config.toml .local/episodic-memory/memory.db .local/p3b-20261126/session-a.events.json` confirmed all three ignored. Initial status/staging/untracked lists were empty; configured fetch/push remote was `https://github.com/SwapyG/episodic-memory.git`. No remote mutation or query was needed for this local-only pass.

## Measured overhead and evidence availability

Twenty sequential calls through an actual local STDIO process, during offline validation while v3 was active (before the final v4 status update); p95 is nearest-rank sample 19/20. These are small-store diagnostics, not statistically independent performance trials or a comparison.

| Operation | Median / p95 | Returned content |
| --- | --- | --- |
| Empty literal `checkpoint` search | 8.914 / 9.852 ms | 0 records; 252 context bytes; 532 tool-data bytes |
| Nonempty `continuation` search | 9.786 / 10.794 ms | v3 only; 1,152 context bytes; 1,610 tool-data bytes |
| Resume | 52.407 / 54.717 ms | 4,232 tool-data bytes |

Database: 118,784 bytes; WAL/SHM absent when measured. Tool-list JSON: 2,919 bytes. A's eight tool results contained 11,297 text bytes, or 12,367 normalized result-envelope bytes. The latter is a reserialized client-result envelope, not a measurement of every STDIO/transport byte. Individual A tool durations ranged 7.126–43.972 ms. A made three searches: initial empty discovery, then current/history verification and a narrower follow-up; ordinary literal-query limitations led to extra search effort. No ranking optimization was attempted without a demonstrated performance defect.

A reported 399,773 input tokens, including 361,088 cached input, hence 38,685 reported uncached input; 2,871 output tokens and a separate 416 reasoning-output counter. Cached input is a subset, not an additional charge category. B returned no usage counters: **NOT_MEASURED**, not zero. The large A aggregate includes normal client/scaffold, repository inspection and repeated context. Token attribution to MCP, model internals or each source file is NOT_MEASURED; bytes cannot establish that attribution. Billing/currency cost, savings and a no-memory comparison are NOT_MEASURED. A's input count exceeds P3A's example; that observation is not evidence that the small tool payloads caused the increase. No hidden reasoning was collected; reasoning items were filtered, while exposed usage counters were retained.

Session-local evidence lives under ignored `.local/p3b-20261126/`. Hashes identify captured bytes, not independent authentication:

| Receipt | SHA-256 |
| --- | --- |
| `session-a.events.json` | `f3f9b35f6250bc52ebe3688ff9756a802d9650e769a4d931191d2c4f3892868a` |
| `session-b.events.json` | `cc5f575a16a2111b1a108c17adefd38060daf27020329af1ada6975ef712c3e1` |
| `original-behavior.json` | `22d3e7d2897901a7009139106974a6b466417d2efedd620463f6ab5e84fd8b23` |
| `fresh-stdio-continuity.json` | `bd549b3a3d4da5ce031ae8319265139ba9122a6817ebe137e1eaa622d8235692` |
| `real-repository-offline-checks.json` | `93ff2970b9474b68671cd1bbdfcecc0acd0841811504bf9f2f48a6fa9e0bf213` |

## Reproduction, gates and remaining work

Offline reproduction requires no client quota or package installation:

```sh
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_checkpoint*.py' -v
PYTHONPATH=src python3 tests/run_offline.py
```

These tests build disposable local Git directories, call the actual public adapter/runtime and launch real CLI subprocesses. They do not substitute for a live model session. Source-tree setup remains `python3 scripts/codex_memory.py setup --root . --configure` on a new checkout; the existing configuration in this working copy should not be overwritten. Use a fresh MCP process after installing this source change. Live reproduction requires restored client availability and a newly authorized bounded attempt: provide task `p3b-tracked-checkpoint`, retrieve status/checkpoint/current and predecessor records, verify them against ordinary source/Git evidence, and independently review/test any edits. Never put the complete saved answer in the fresh prompt or call an offline probe a model run. At a changed revision, reconcile the legacy/stale checkpoint explicitly before expecting resume.

| Gate | Result | Evidence or blocker |
| --- | --- | --- |
| A — historical correctness | PASS | Frozen bytes and stored-output verification preserved |
| B — regressions | PASS | Original 267 unchanged; all 289 pass |
| C — real work | PASS offline | Actual adapter limitation repaired in this repository by parent engineer |
| D — real fresh-agent memory use | **BLOCKED** | A used MCP, but B hit usage limit before retrieval |
| E — continuity | PARTIAL / live blocked | A saved; fresh STDIO recovered exactly; no successful B model turn |
| F — behavioral correctness | PASS within specified scope | Four prospective tests plus 18 edge/adversarial tests |
| G — failure safety | PASS offline / live fallback untested | Real API probes and regression suite; no general semantic-conflict guarantee |
| H — isolation | PASS for observed work | Scoped source/Git access; no unrelated/frozen edits, staged private artifacts or credential exposure observed |
| I — reproducibility | PASS offline / live blocked | Commands and local receipts available; no repeatable live B success yet |
| J — overhead observability | PASS with explicit gaps | Actual tool timing/bytes/client counters; attribution and billing NOT_MEASURED |

**Overall: NOT PASSED — external client usage limit blocks the required live path.** Passing offline tests is not commercial readiness, arbitrary-project reliability, scientific superiority or proof that memory outperforms repository/Git/notebook controls. No independent review is claimed. The next step is a separately authorized bounded fresh-session verification once client access is available, not P3C or a broad campaign.

Changed files: adapter `__init__.py`, new `compatibility.py`, new `test_codex_checkpoint_acceptance.py`, new `test_codex_checkpoint_compatibility.py`, this report, README, AGENTS and roadmap. No global Codex configuration, existing tests, frozen runtime, benchmark artifacts, UI or dependency file changed. The verified offline implementation and truthful blocked report are committed locally; the resulting exact SHA is returned after creation, since the commit cannot embed itself. No push, deployment, history rewrite or further phase.
