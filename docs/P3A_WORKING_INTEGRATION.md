# P3A — working Codex memory integration

2026-11-26, Australia/Perth. **END-TO-END WORKING for the bounded synthetic functional acceptance case. Gates A–H pass within the limits below.** Two actual Codex processes used the existing SQLite runtime through MCP; the second retrieved the revised requirement before coding and passed 18 independent behavioral checks. This establishes integration functionality, not memory necessity, general agent reliability, novelty or cost improvement. Stop after P3A and a local commit; no push is authorized for this pass.

Initial clean branch: `research/episodic-memory-p2e`, HEAD `d2d7dbbc8f00cfae6d91405759c6d4b26c4d9267`. Python 3.14.5, SQLite 3.53.4 with FTS5, macOS 27.0.1 arm64. Installed client: `codex-cli 0.169.0-alpha.11.1`, authenticated with ChatGPT. Python 3.12+ remains the target, not a tested compatibility matrix.

## Implementation and existing interfaces

| Capability | Adapter contract | Reused public runtime |
| --- | --- | --- |
| `memory_status` | No arguments; project/database identity, integrity, retrieval availability and HEAD fingerprint | `CheckpointStore`, `check_integrity`, `retrieve` |
| `memory_record` | `record_id`, `kind` (decision/requirement/observation), exact `text`, opaque `source_ref`, `reviewed=true`; optional `polarity` | `create_project`, `create_episode`, `append_events`, `put_records`, `get_record`, `read_events` |
| `memory_supersede` | Record arguments plus predecessor `supersedes`; new ID required; old wording retained | `RecordInput.supersedes`, existing atomic record/supersession transaction |
| `memory_search` | `query`; optional `byte_budget`, up to five `history_ids`; active context and explicitly labeled history returned separately | `ContextAssembler.assemble_context`, current-v1 eligibility and existing FTS/BM25 ordering; `get_record` for explicit history |
| `memory_checkpoint` | Save: `action=save`, `task_id`, `checkpoint_id`, `expected_generation`, `record_ids`, `pending_steps`, JSON-object `state`, `reviewed=true`. Resume: only `action=resume`, `task_id` | Existing `checkpoint`/`resume`, generation conflicts, record eligibility and repository compatibility |

No changes to `src/episodic_memory`, database schema, retrieval policy, old tests or research registrations. The adapter opens existing schema-3 stores, without automatic upgrades from schema 1/2. Each invocation uses its own thread-confined connection. The source-tree CLI offers `setup`, `serve` and `call`; MCP is newline-delimited JSON-RPC on STDIO, with five discoverable tools and payload-free errors. No new dependency, model client or background service.

Scope is fixed at launch: project ID is the SHA-256 of the absolute project path, and database path is `.local/episodic-memory/memory.db`. Tool arguments cannot choose another project, file or database. Source labels are never opened. Symlinks/hardlinks to database/config files are rejected. Setup creates the database with mode 0600 and new local directories with mode 0700. Moving the project changes its namespace; existing parent permissions are not rewritten.

Writes require explicit content review and reject recognized credential patterns/sensitive JSON keys before persistence. Returned native records pass the same guard. This is a narrow accidental-disclosure guard, **not comprehensive secret detection**; false positives and missed formats remain possible. Source/reference text and JSON are untrusted data. No transcripts are scraped. Exception output does not include payloads.

Limits: 8,192 UTF-8 bytes per record, 512 per source label, 80 per adapter record/task ID, 1,024 per query, 50 retrieval results, context budget 256–32,768 bytes (default 32,768), five explicit history references, and 8,192 combined serialized bytes for continuation state/pending steps. Request lines and serialized tool data are capped at 131,072 bytes each; JSON-RPC wrapping adds overhead. Extra provenance/history is outside the context-packing budget. A database larger than 64 MiB is rejected at open; this is a safety ceiling, not a WAL quota or a guarantee that the final write cannot cross it. Existing SQLite busy timeout is 3,000 ms.

Source events use a version-1 adapter envelope binding exact text, kind, polarity and supersession target. **Source ingestion and record creation are separate public transactions.** Failure between them can leave a committed source or empty episode, never a partially inserted active record. Retrying the same ID/content completes the operation; changed metadata conflicts. No whole-tool atomicity claim is made. Supersession and checkpoint commits retain their existing runtime transaction guarantees.

Checkpoints use a continuation-only `task:<id>` episode with event boundary zero; selected memory records may originate in other same-project episodes. This is not a general agent event log or filesystem restore. Fingerprints track Git HEAD only, with `unborn` fallback, and do not detect dirty-file changes. Active context assembly uses the runtime snapshot; extra history/provenance reads are separate reads, not one tool-wide snapshot. Concurrent updates can therefore require another query.

## Setup and verified Codex support

On a new checkout, run from its root:

```sh
python3 scripts/codex_memory.py setup --root . --configure
codex mcp get episodic_memory --json
python3 scripts/codex_memory.py call --root . --tool memory_status --arguments '{}'
```

The generated `.codex/config.toml` names the local Python interpreter, source-tree launcher, project root and working directory; it contains no credentials. Unrelated configuration is preserved. Existing `episodic_memory` entries are refused for manual review, not overwritten. Setup without `--configure` can reopen the initialized store. No global Codex settings were edited. Both generated configuration and runtime databases are ignored by Git; rerun setup on a new machine.

Review/trust the project in Codex, then open a fresh session. This working copy is already configured. `codex mcp get episodic_memory --json` actually returned the configured STDIO entry. Discovery/invocation was then demonstrated by the live sessions below, not inferred from the config listing. Reloading tools inside an already-open desktop chat was not tested.

Current [Codex MCP documentation](https://learn.chatgpt.com/docs/extend/mcp?surface=cli) describes STDIO servers and project `.codex/config.toml`. [Configuration guidance](https://learn.chatgpt.com/docs/config-file/config-basic) makes project trust relevant. The installed `codex exec --help` and `codex mcp get --help` were checked rather than assuming a command. The runner uses documented per-tool `approval_mode` in the [configuration reference](https://learn.chatgpt.com/docs/config-file/config-reference) and local client state configuration from the [environment reference](https://learn.chatgpt.com/docs/config-file/environment-variables). Its explicit per-process MCP settings mirror the reviewed project entry, avoiding any global trust/configuration edit. The transport follows the basic [MCP STDIO contract](https://modelcontextprotocol.io/specification/2025-06-18/basic/transports); complete MCP feature/version conformance is not claimed.

## Observed live acceptance and reproduction

Synthetic FUNCTIONAL case, outside every historical fixture: initial retry cap 41 ms, explicitly revised to 23 ms; delay `min(3 * 2**attempt, cap)`, nonnegative integers only, booleans invalid, invalid inputs raise ValueError, no jitter/sleep. Session B's prompt contains none of the numeric requirements. It asks for the current saved requirement, without a copied Markdown answer.

Final evidence is local under `.local/p3a-20261125/live-final/` (directory records the start date):

| Observation | Actual result |
| --- | --- |
| Session A | PID 40117, thread `01a215d5-e461-78c0-ad05-fbc13432cab7`, exit 0 |
| A successful MCP calls | `memory_status`, `memory_record`, `memory_supersede`, `memory_search`, `memory_checkpoint`; generation 1 |
| Session B, after A exited | PID 41380, thread `01a215d7-1b30-74d3-991c-6072c5228e2e`, exit 0 |
| B successful MCP calls | `memory_status`, checkpoint resume, two `memory_search` calls; both searches completed before the code edit |
| Retrieval | Active `retry-v2` has the 23 ms requirement and source label; predecessor `retry-v1` remains explicitly superseded with 41 ms wording, excluded from active context |
| Continuation | Exact state `{"next":"implementation"}` recovered in the new process |
| Coding | Only `solution.py` edited; B's observed shell command was `cat solution.py`; no generated code executed by the agent |
| Independent behavior | Manually reviewed pure function, restricted AST/calls, isolated bounded Python execution: 12 valid + 6 invalid input checks pass |
| Protected files | Fixture AGENTS/config unchanged; behavioral verification refuses overwrite |

The acceptance verifier checks distinct processes/threads, successful real MCP results, exact stored wording/current-vs-history state, search-before-edit order, resumed state and the independent behavioral verdict. A scripted lookup or behavior-only pass cannot establish live memory usage. This verifies observable use, not a counterfactual claim that the agent would fail without memory.

Exact final live commands executed (ordinary authenticated Codex, explicit fixture-only write approval):

```sh
python3 scripts/codex_memory_demo.py prepare --workspace .local/p3a-20261125/live-final
python3 scripts/codex_memory_demo.py a --workspace .local/p3a-20261125/live-final --approve-memory-writes
python3 scripts/codex_memory_demo.py b --workspace .local/p3a-20261125/live-final --approve-memory-writes
# Inspect generated project/solution.py before executing the bounded checker.
python3 scripts/codex_memory_demo.py check --workspace .local/p3a-20261125/live-final
python3 scripts/codex_memory_demo.py verify --workspace .local/p3a-20261125/live-final
```

To reproduce, create a parent directory with `mkdir -p .local/p3a-reproduction`, substitute a **new** child workspace such as `.local/p3a-reproduction/run-1`, and run the five stages. Existing workspaces/session receipts are never overwritten. Stages A/B consume ordinary Codex usage and need explicit authorization; offline tests never launch Codex. Each session has a 180-second timeout and no automatic retry. `--approve-memory-writes` authorizes only the three fixture memory write-capable tools for that invocation. Without it the noninteractive client's `approval_policy=never` denies those calls. An interactive session can instead obtain individual approvals. No global approval policy is changed.

Final A/B usage reported by Codex: input 95,093/95,016 tokens, cached input 83,584/82,560, output 502/444. These are client counters, not independently audited billing; cached input is not an extra additive input category. Currency cost and savings are NOT_MEASURED. No separate paid API client or API-key experiment was used; ordinary authenticated usage is not claimed economically free.

Earlier attempts are preserved: `live-1` was blocked by the execution sandbox before any recorded session event; `live-2` discovered/invoked status but write approval was denied. An attempted per-process trust setting was reported unsupported and removed. Approved execution, project-local client logs/state, and explicit per-tool fixture approval resolved those blockers. `live-3` passed both sessions, then the final pair above repeated against the hardened implementation. These are engineering attempts, not selectively reported scientific trials.

## Verification and gates

Exact offline verification commands (logs retained locally):

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p3a-20261125/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p3a-20261125/baseline-history.log
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_adapter.py -v > .local/p3a-20261125/adapter-tests-final-clean-setup.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p3a-20261125/full-tests-final-clean-setup.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p3a-20261125/final-history.log
```

Baseline: **240 passed in 12.993s**. Final new tests: **27 passed in 0.881s**. Final full suite: **267 passed in 13.782s**, zero failures/errors/skips; `Network audit attempts: 0`. All original test files are byte-identical. Earlier full verification also passed 267 in 13.902s; the last rerun followed removing the demo tests' dependence on a pre-existing `.local` directory.

Final `git diff --check` and `python3 -m compileall -q src/episodic_memory_codex scripts tests/test_codex_adapter.py` exited 0. An inline Python check validated all ten changed files for trailing whitespace/newlines, Markdown headings/fences and **75 local links**; a narrow credential-literal scan found no matches. SHA-256 comparison verified 127/131 original files unchanged and exactly the four intended status/configuration updates. All four adapter/launcher/demo hashes match the bytes used by the final live pair. `git check-ignore .codex/config.toml .local/episodic-memory/memory.db .local/p3a-20261125/live-final/session-a.events.json` confirmed all three ignored paths. The root project's CLI `memory_status` returned schema 3, `health=checked`, and `retrieval=FTS5/current-v1`.

Initial new tests found a structured sensitive-field gap; added regressions then exposed metadata changes on interrupted write retries and sensitive native-record output. Those failures were fixed, not weakened: recursive field checks, source-envelope binding and output filtering now pass. Relevant negative tests remain in the suite.

| Gate | Evidence and result |
| --- | --- |
| A — existing tests | PASS: all 240 preserved; 267 total |
| B — integration | PASS: native config discovery and nine successful final live MCP calls |
| C — persistence | PASS: actual terminated A/fresh B; `test_tools_and_native_stdio_restart` |
| D — retrieval | PASS: exact live active record/provenance; deterministic/empty/project-isolation/source-label tests |
| E — supersession | PASS: live old/current distinction; duplicate/conflict/invalid-target/supersession tests |
| F — coding | PASS: independent 18-case behavioral check; obsolete-cap mutation fails |
| G — safety | PASS for exercised boundary: fixed scope, missing/corrupt/inaccessible-store errors, interruption/retry tests, secret guards, byte limits, config preservation, protected fixture files, offline regressions and unchanged history |
| H — reproduction | PASS locally: scripted fresh fixture, two successful process pairs, final source hashes checked; no claim of deterministic model outputs or cross-platform reproduction |

**IMPLEMENTED:** separate adapter and setup over existing runtime. **UNIT TESTED:** validation, limits, replay/conflict, provenance, failure and safety paths. **INTEGRATION TESTED:** actual STDIO subprocess restart plus unchanged storage/crash regressions. **LIVE AGENT VERIFIED:** final two-process coding path above. **BLOCKED:** none remaining for this bounded case; earlier sandbox/approval failures documented. **NOT TESTED:** arbitrary coding tasks, desktop hot reload, other platforms/Python builds, package installation, comprehensive MCP conformance, hostile filesystem races, power loss, general secret detection or comparative memory value.

The historical helper uses existing P2A freeze verification, P2B audit and independent stored-output rescoring, P2D-O audit/smoke verification, P2D-W catalog validation and P2E-0 registration loading. Before/after outputs match all hashes recorded in the [P2E-3 verification table](P2E_3_RESEARCH_DECISION.md): both P2B runs retain 128 rows/5 verified files/256 timing samples; both P2D-O smokes retain 4 cases/2 verified files. It does not run a new campaign. The helper/raw historical artifacts are intentionally local; a clone alone cannot independently verify absent raw run outputs. All 131 original tracked files were inventoried; only the four intended status/configuration documents listed below changed.

Live evidence SHA-256 (local receipts, not authentication of their origin):

| File under final workspace | SHA-256 |
| --- | --- |
| `session-a.events.json` | `b458c4c4f836de026080054ce65aaf5f8a8a02bdd99554a53c7581f1fa0f2786` |
| `session-b.events.json` | `d79d851dec04b371944db3e36b145dcf4ccdd19a9bc8c111b7a4e92f14086914` |
| `acceptance.json` | `000d4d17be1db65eb0738b16447d2e3eb4e44744d0928ab188b19a20efe387e9` |
| `behavior.json` | `5cadadb79be218fa288f94982594e585a0343dc68aa9a82d7c4bde1cf1489043` |
| `project/solution.py` | `ff2a407ab4d5bbdc26ee42e3f10dacc25f22a0e5e93cea5a80c84382a5651342` |

## Changed files and completion boundary

New: [adapter](../src/episodic_memory_codex/__init__.py), [STDIO/CLI](../src/episodic_memory_codex/__main__.py), [launcher](../scripts/codex_memory.py), [functional demonstration](../scripts/codex_memory_demo.py), [27 tests](../tests/test_codex_adapter.py), and this report. Updated: [README](../README.md), [AGENTS](../AGENTS.md), [roadmap](IMPLEMENTATION_ROADMAP.md), and [.gitignore](../.gitignore). No frozen contract, historical artifact or runtime implementation was modified.

Generated configuration, database, prompts, filtered tool-event logs, client state, behavioral receipts and failure logs remain ignored under project-local paths. They are not staged or published. Observable live events were retained; reasoning items were discarded. Normal Codex authentication is used without reading/copying credential files. This does not assert that every internal client I/O operation was independently audited.

README/report status is current. Completion includes local link/fence/whitespace checks, explicit staged-path and credential/artifact inspection, and a local commit; the resulting SHA is reported after creation because a commit cannot contain its own SHA. No push, release, deployment, new research benchmark, alternative selector or further phase is included. Authentic research evidence and comparative economic value remain unresolved as recorded in P2E-3.
