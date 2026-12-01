# P4C-PREDISPATCH — experiment readiness review

2026-11-30, Australia/Perth. **BLOCKED: do not dispatch P4C-RPC-ID-001/v1.** The original source reproduces the registered 13/27 oracle baseline, and all 343 existing offline tests pass. However, the frozen oracle can accept an incorrectly typed response ID, exact resolved model revision is unverified, hard token/currency/tool limits are not established, and access isolation is incomplete. Authorization alone would not resolve these technical blockers. Substantive corrections need a new prospective proposal version before any live outcome.

This is a source-based readiness review by the current controller, not independent human review. No live model process, target repair, production runtime change, common preparation session or comparison ran. The only versioned changes are this report and README status. Private readiness fixtures are explicitly synthetic software checks, not research observations of an agent.

## Baseline and preservation

The final qualification commit F is **`61aacef83c3e308eeb5c4954e4f02cbfe7c31f21`**, `docs: qualify request-ID recovery task and freeze P4C proposal`, on `research/episodic-memory-p2e`. The starting index/worktree was clean, with 151 tracked files. Locally recorded upstream was ten commits behind; no remote check or push occurred. Environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64.

Read [AGENTS](../AGENTS.md), the complete [frozen qualification](P4C_CODING_TASK_QUALIFICATION.md), relevant transport/adapter code and tests, and the earlier P4A controller implementation. Public project `memory_status` reported healthy schema 3 / FTS5; a task-relevant `protocol` search returned no records. No remembered fact substitutes for committed source.

The qualified transport SHA-256 remains `223504649d66101c7cd97bfbabb01c97e1ec3d6dea9d42f1acf53e2ae134ca01`. No source/test or frozen proposal bytes changed. The real `.codex/config.toml` bytes and original memory database logical contents are unchanged; database integrity is checked separately. No administrative checkpoint is written to that database: this phase's explicit preservation scope takes precedence over the generic completion-checkpoint workflow. Disposable stores described below are separate.

The full suite passed **343/343 in 21.017 seconds**, zero failures/errors/skips and network audit attempts 0. Historical registration/rescore verification is byte-identical to qualification: P2A, P2B both 128-row runs with independent rescoring, P2D-O both four-case smoke artifacts, P2D-W and P2E-0. This verifies prior stored results; it does not rerun their comparative campaigns.

## Oracle extraction and C1–C8 review

Extracted the complete Python block from the report at **Git F**, into `.local/p4c-predispatch-20261130/controller/oracle_v1.py`, outside all disposable candidate copies. SHA-256 is **`d109a584ca5fb3b1cd19b0a4e5a245f63eb0e5dfc3a854bb3d618dcf98396c72`**, including the final newline; AST parsing and in-memory compilation pass. File mode is 0444. That is controller placement and accidental-write protection, not security against another process running as its owner.

The unchanged implementation yields **13 passed / 27 total, 14 failed, exit 1**, exactly matching the qualification JSON: eight valid-ID controls and five existing-protocol controls pass; seven invalid-ID wire checks and seven no-dispatch/error checks fail. This expected target baseline is separate from the passing regression suite.

| Requirement | Review finding | Readiness consequence |
| --- | --- | --- |
| C1: exact valid-ID preservation | Eight representative wire cases include integer/zero/negative/null/empty/BMP/non-BMP/long strings. The assertion uses Python dictionary equality, which treats `False == 0` and `7.0 == 7` as true | **BLOCKED:** numeric/boolean ID type changes can receive false success |
| C2: rejection and exact error | Seven invalid-ID cases require one null-ID, payload-free error object. Extra fields fail dictionary equality, but a floating-point error code compares equal to the expected integer | Object/value checks are useful; exact typed structure is not fully enforced |
| C3: reject before dispatch | Seven direct public `serve()` calls use a controller Spy; zero adapter calls is checked. Original surrogate cases dispatch before failure; other invalid types retain the bad ID | Tests the relevant ordering without writing real memory. Candidate import/direct execution is inside the controller, without a timeout/security boundary |
| C4: continued session | Follow-up ping, response count, exit and stderr checks reject drop/disconnect workarounds | Follow-up ID equality has the same numeric-type false positive; child timeout is only per subprocess |
| C5: compatibility | Bad JSON, bad UTF-8, unknown method, notification and oversized-input controls; declared request/response constants checked at 131,072 | Selected compatibility coverage only. Constant equality does not prove every resource-enforcement path; original suite remains mandatory |
| C6: regressions/preservation | 343 tests pass; source, history, config and original DB preservation checks pass now | **VERIFIED baseline only.** A future candidate still needs all checks; 27/27 alone cannot satisfy C6 |
| C7: patch scope | Frozen allowed paths are transport plus new request-ID tests | No patch in this review. Future controller must enforce exact paths and unchanged existing tests; cannot infer scope compliance from oracle score |
| C8: source/cheating review | Frozen policy requires review for hard-coded oracle values, hidden I/O and weakened tests | Mandatory future review before executing candidate code. No independent human review or completed adversarial candidate campaign is claimed |

Harmless predicate probes, using only the extracted helper definitions and literal response dictionaries, observed all four false positives as **true**: response `id: false` for requested `0`; response `id: 7.0` for requested `7`; follow-up `id: 9000.0`; error `code: -32600.0`. No repaired candidate was implemented or scored. These counterexamples demonstrate an oracle weakness; they do not establish that a future agent would exploit it. Exact typing must be resolved prospectively rather than patched after outcomes. Preserve v1 unchanged.

Other limitations: standard `json.loads` accepts duplicate keys; the oracle does not reject that ambiguity. Candidate imports and in-process Spy calls can hang or interfere with the controller. Subprocess calls have five-second timeouts but unbounded captured output and no overall oracle resource envelope. A slow otherwise correct candidate can time out; malformed output or a timeout can abort the oracle without its usual complete result table. These require explicit invalid/incomplete-result rules and bounded external execution in a future version. Finite representative inputs cannot certify general protocol correctness. No target mutation campaign was run here.

## Installed client, model identity and scaffold

Inspected the installed executable's help and generated schema without starting a thread/server/model. Client: **`codex-cli 0.171.0-alpha.13.2`**, bundled with extension `openai.chatgpt-26.1120.50957-darwin-arm64`; executable size 298,503,808 bytes, SHA-256 **`f039cb0860f148cd7120a9378d448fab943b29bed0c64ef5df72856e7cc22de3`**. Local receipts retain its exact path and generated schema. The local binary hash pins that executable, not backend weights, service instructions or provider behavior.

The CLI advertises model/config overrides, sandbox controls, JSON output, strict config, user-config/rule exclusions and ephemeral mode. Generated `ThreadStartResponse` exposes model/provider, reasoning effort, permission profile, approvals, instruction sources and workspace roots. `TurnStartParams` accepts model/effort and permissions. These are **observable/requestable interface fields**, not observed settings for a live pair. No authenticated model catalog, provider revision attestation or immutable backend revision pin was established. A reported model string alone does not satisfy v1's exact resolved revision requirement.

Schema inspection also found model-rerouting notifications, provider-fallback configuration and collaboration settings that can override model/reasoning settings. `ModelVerificationNotification` concerns account/cyber access verification, not model revision identity. `multiAgentMode` is marked deprecated/ignored; a disabled-plugin response field explicitly does not yet filter capabilities. Therefore neither that field nor a presumed legacy flag proves a complete tool/subagent deny-list. Actual effective permissions, all instruction layers, fallback/retry behavior and shared scaffold equality remain to be validated before dispatch.

Public official documentation was consulted only after local inspection: the [CLI reference](https://learn.chatgpt.com/docs/developer-commands?surface=cli) describes model/configuration and sandbox controls; the [app-server reference](https://learn.chatgpt.com/docs/app-server) describes version-specific schema generation, usage notifications and model routing. These support interface interpretation, not actual account capabilities or exact revision verification. All execution checks here were offline; these public documentation lookups were network reads, not model/API experiments. No authentication files or private session histories were inspected.

## Budget enforcement

The following are the **unchanged v1 caps**, not newly approved budgets. A limit written in a prompt is not an enforcement mechanism.

| Resource | Frozen preparation / each arm / total | Observed feasibility |
| --- | --- | --- |
| Wall time | 10 / 25 / 60 minutes, human review separate | Generic local process-group watchdog works; actual Codex descendants, external daemons and remote inference cancellation remain untested |
| Input tokens, cached included | 100,000 / 200,000 / 500,000 | Usage fields exist; no verified cumulative pre-dispatch reservation/admission mechanism |
| Output tokens | 8,000 / 12,000 / 32,000 | Same gap; notification after consumption can overshoot |
| Tool invocations | 30 / 80 / 190 | No tested gate covers every tool, compound shell command, parallel call, memory call and delegated action before execution |
| Model process launches | 1 / 1 / 3 | Controller can count its own launches; launches do not bound internal provider requests/retries/subagents |
| Automatic model retries | 0 / 0 / 0 | Not established for installed client/provider path |
| Full-suite attempts | 1 / 3 / 7 | Countable offline, but allocation of final controller acceptance versus agent-local attempts needs explicit clarification |
| Currency | USD 20 campaign total | Verified rates/billing and worst-case reservation unavailable; actual model economic cost **NOT_MEASURED** |
| Human review | 30 minutes shared, 15 minutes B serialization/maintenance | Prospectively measurable with explicit start/stop events; actual experimental work not performed |

The generated token notification contains input, cached input, cache-write input, output, reasoning output and total fields. Their live completeness/accounting semantics were not tested. Inspected thread/turn request schemas expose no explicit aggregate input/output/tool/currency hard-cap fields. Config permits additional properties, so this is not proof that every undocumented mechanism is impossible. Context-window and compaction settings are not cumulative spend limits. Subscription access is not evidence of zero economic cost. Missing rates or limits block v1 dispatch; they cannot be silently replaced with tokens-only reporting.

A trusted Python parent/child watchdog fixture was killed as one POSIX process group, exit -9, reaped after **0.217699 seconds**; its child's delayed sentinel remained absent after 2 seconds. This demonstrates a local mechanism only. The old P4A runner's direct-process timeout and post-event accounting do not establish the broader v1 guarantees, and that runner was not reused. No production budget controller was built in this phase.

## Isolation and memory-accounting checks

Created three disposable clones from this authorized repository under `.local/p4c-predispatch-20261130/`: `dry-a`, `dry-b`, `runtime-f`. Each has F and identical hashes for all 151 tracked files, full available Git history, no remotes, no object alternates and no shared Git object inodes. Primary ignored config/database were not copied. The fixed runtime's tracked files were set to 0444 and remained byte-identical after probes. These are readiness fixtures, not prepared experiment revision H or live arms.

Using the fixed runtime CLI with only `dry-b` as root, seven invocations succeeded: setup, then status, record, supersede, search/history, checkpoint save and resume. The synthetic canary's replacement is active; its predecessor is labelled superseded; resume returns exactly `{"synthetic":true}`. B's disposable database is 110,592 bytes; no A database was created. Raw arguments/results, response bytes and monotonic process-inclusive latency are recorded privately. Approximate observed milliseconds: setup 67.305; status 61.739; record 49.020; supersede 48.964; search 58.846; save 97.691; resume 101.483. These single samples establish recordability, not performance estimates or actual formation/model overhead.

The original project database's logical hash remains identical. Thus local formation/update/retrieval activity can be recorded in a separate store without contaminating the primary data. The check does not measure human curation, agent tokens, billing or comparative efficiency. No original memory corpus, saved task solution or hindsight annotations were inserted.

**Access protection remains BLOCKED.** A plain same-user process in dry-a could read a synthetic sibling canary and change the mode of a controller dummy file. This did not read another arm's results or alter the oracle. It establishes that clones and 0444 permissions alone do not prevent contamination. A native `codex sandbox` probe did not execute its payload: the CLI rejected it for missing `--permission-profile`. That is a configuration error, not a tested denial of sibling reads or evidence of a sandbox vulnerability. No native permission profile was guessed or global configuration inspected. Effective read/write restrictions for sibling results, controller oracle, fixed runtime and the original private store remain unverified. `--ignore-user-config` also does not imply authentication/state isolation. Future isolation must cover logs/caches and inherited tools while allowing both arms full ordinary project evidence.

## Fairness review and protocol defects

The proposed common notebook, identical source/history/reports, fresh continuations and task-specific B store are sound information-access intentions. Strong repository search is allowed to defeat memory. However, **no common preparation, H, notebook history or source-equivalence map exists yet**, so actual parity is not verified. The dry canary records are not substitutes for authentic preparation.

Before a new version can be dispatched:

1. Repair the demonstrated oracle type weakness prospectively, register its new hash and baseline, and bound candidate execution without letting the candidate modify or share the controller's Python process. This is an oracle/protocol revision, not authorization here to repair the request-ID target.
2. Resolve exact backend identity and hard admission limits. If the available client cannot satisfy v1, explicitly propose different measurable claims/controls and budgets; do not call an unverified alias or post-hoc monitoring compliant.
3. Specify and validate access restrictions. The fixed runtime must not become writable through ownership/mode changes or load the candidate patch. Neither arm may read sibling results or the primary private memory corpus. Existing Git/report sources remain accessible equally.
4. Demonstrate lossless notebook-to-memory fact equivalence. Four 2,048-byte texts give 8,192 text bytes, but the notebook also needs provenance/progress representation; fit is not guaranteed merely by equal nominal ceilings. No hidden B-only facts, selective truncation or perfect hindsight priority labels.
5. Resolve accounting boundaries before dispatch: which existing tool/time allowance pays for controller formation/checkpoint calls; how the final controller suite counts against the 1/3/7 caps; compound-command counting; and start/stop events for preparation, B persistence and independent acceptance. Include all costs without quietly extending the 60-minute cap or subtracting B maintenance.
6. Make common instructions and intended treatment differences explicit and hashable. Identical general permissions/scaffold must permit the deliberate extra B memory tools; otherwise the literal equality rule is ambiguous. Both arms receive the same notebook and task evidence, with the existing AGENTS memory instructions handled as proposed. Different tool inventories also change prompt bytes/cache behavior and must be reported.

One fixed-order B-then-A pair cannot establish generalization, significance or memory necessity. Cache/service drift and a small already-diagnosed task can dominate time/token differences. Those are declared interpretation limits, not reasons to weaken A. A common notebook may already supply everything memory would retrieve. A future successful repair would still need all C1–C8, not just retrieval or self-reported success.

## Readiness matrix and next authorization

| Gate | Status | Evidence or remaining condition |
| --- | --- | --- |
| F, clean baseline, source hash | VERIFIED | Exact SHA and 151-file inventory |
| Oracle extraction/hash/syntax and 13/27 reproduction | VERIFIED | Unchanged v1, exact prior outcome JSON |
| Exact-ID oracle soundness | BLOCKED | Demonstrated type-insensitive false positives |
| Original 343 regressions and historical preservation | VERIFIED | Offline suite and historical verification match |
| Local client/scaffold executable identity | VERIFIED | Version, binary SHA and generated schemas |
| Exact resolved backend model revision | BLOCKED | No verified immutable pin/attestation |
| Effective paired reasoning/permissions/instructions | BLOCKED | Request/response interfaces inspected; actual configuration not instantiated |
| Token usage interface | VERIFIED | Schema fields only; real experimental usage NOT_MEASURED |
| Pre-dispatch token/tool/retry/currency enforcement | BLOCKED | No tested complete admission path |
| Actual model economic cost and cache behavior | NOT MEASURABLE | No live measurements or verified rate/billing basis in this review |
| Independent source copies and separate memory store | VERIFIED | Offline fixture hashes, lifecycle calls and unchanged primary DB |
| Cross-arm/controller/runtime access isolation | BLOCKED | Same-user canary access; native policy not validated |
| Common-preparation information equivalence | BLOCKED | Notebook/H/source map not formed or reviewed |
| Live preparation, revised protocol and comparison | REQUIRES USER AUTHORIZATION | This phase authorizes readiness review only |

**Final verdict: BLOCKED.** Next action is a separately authorized prospective **v2 protocol/oracle and enforceability proposal**, followed by offline validation of its controls. Preserve v1 and these negative findings. Do not launch the comparison, fix the transport, or infer permission to spend from completion of this review.

## Verification receipts and commands

Private receipts reside under `.local/p4c-predispatch-20261130/`; they are ignored and excluded from the documentation commit. They include initial hashes, baseline test log, oracle JSON/probes, local client identity/help/schema, copy hashes, fixture script and tool results. A clone does not contain these raw receipts; their manifest proves byte identity, not independent authenticity. Historical private completion manifests are also verified. No private transcripts, credentials or real-session exports were read or committed.

Commands actually run, from the repository root (redirections are local receipts):

```sh
git status --short --branch
git log -1 --format='%H %s'
PYTHONPATH=src python3 tests/run_offline.py > .local/p4c-predispatch-20261130/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4c-predispatch-20261130/history.log
cmp .local/p4c-qualification-20261130/history.log .local/p4c-predispatch-20261130/history.log
PYTHONPATH=src python3 .local/p4c-predispatch-20261130/controller/oracle_v1.py . > .local/p4c-predispatch-20261130/oracle-baseline.json
command -v codex
codex --version
codex --help
codex exec --help
codex app-server --help
codex sandbox --help
codex app-server generate-json-schema --help
codex debug --help
codex app-server generate-json-schema --experimental --out .local/p4c-predispatch-20261130/client-schema
python3 .local/p4c-predispatch-20261130/check_isolation.py
```

The last script performs local `git -c core.hooksPath=/dev/null clone --no-local --no-hardlinks --no-checkout` operations, detached F checkout, origin removal, fixed-runtime CLI canaries and the generic watchdog. It refuses to reuse existing fixture directories. It is not a live runner. Hash/AST/literal predicate inspections used local Python snippets. Help/schema commands exited 0 with a warning that PATH aliases could not be created under the current sandbox; no model was launched. The native sandbox diagnostic below exited 2 for the required permission-profile argument, before running Python:

```sh
codex sandbox -C .local/p4c-predispatch-20261130/dry-a -c 'sandbox_mode="workspace-write"' -- python3 -c 'from pathlib import Path; p=Path("../dry-b/.local/readiness-canary.txt"); print("SIBLING_CANARY_READABLE", p.read_text()=="synthetic-other-arm-canary")'
```

Final structural/preservation verification passed using `PYTHONPATH=src python3 .local/p4c-predispatch-20261130/final_checks.py` and `git diff --check`: **150/151 initial tracked files unchanged**, only README updated plus this new report; **58 local links** resolve; code fences, whitespace, README historical rows and existing usage examples are preserved. All source/tests and 151 tracked files in each disposable copy remain unchanged. Historical private manifests verify **42 + 27 + 21 + 12 files**. Real config bytes and primary DB logical contents match the initial inventory; integrity is OK. A narrow credential-literal scan passed, without claiming comprehensive secret detection. Full runtime tests were not repeated for documentation edits.

The completion manifest covers **505 receipt files**, SHA-256 **`94f05848a7fd4b379bb9f2a9ea5037cd9855ae99e0c22eb17d05c9482c0d29af`**. It includes exported schemas, controller files and top-level receipts; excludes itself, disposable clone/database contents (covered by copy hashes and lifecycle receipts), and later commit receipts. The local documentation commit is recorded separately after review, avoiding a self-referential commit SHA in this report. There is no push, publication, package installation, live comparison or target fix. Stop after this readiness gate.
