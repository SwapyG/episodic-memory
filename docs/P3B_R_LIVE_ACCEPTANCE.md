# P3B-R — live acceptance closure

2026-11-26, Australia/Perth. **Fresh-agent retrieval, checkpoint continuity and code review VERIFIED. No agent-written implementation occurred.** This closes the usage-blocked verification path, not the original requirement that a fresh agent implement a maintenance change. No P3C, redesign, runtime/test edit, model retry, API fallback or push.

## Revision, preflight and actual session

Reviewed branch: `research/episodic-memory-p2e`. Initial clean HEAD and exact P3B implementation commit: **`aa5228665b78024b4dc326aaa870b2c8692b2080`**. The fresh agent reviewed its diff from P3A `b180be0357a0ce82f66a6c81fb3b95fbbdd214ea`. All 141 tracked files remained byte-identical and Git status stayed clean through the live review and subsequent local diagnostic probes. The later four-file documentation update does not change that reviewed implementation; its commit SHA is reported separately after creation.

Read AGENTS, the [P3B report](P3B_REAL_REPOSITORY_ACCEPTANCE.md), current adapter/compatibility code and both checkpoint regression files. Preflight full suite: **289 passed in 17.758 s**, zero failures/errors/skips, network attempts 0. Existing historical verifier outputs matched the P3B final results. Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64; live agent also observed Git 2.49.0.

Installed client `codex-cli 0.169.0-alpha.11.1` reported authenticated ChatGPT login. `codex mcp get episodic_memory --json` confirmed the actual project-local launcher/root. Config SHA-256: `484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`. No global configuration was edited, and no credential files were inspected or copied. One explicitly approved fresh process ran with the real MCP server, scoped checkpoint-tool approval and a 420-second ceiling; no automatic retry. Normal repository/Git access was available, and the prompt contained the task identifier and verification instructions, not saved memory wording.

**PID 31156**, thread **`01a21833-25fd-7fe0-89e2-5e0d9edda0e8`**, exit **0**, elapsed **79.395 s**. This is distinct from original P3B A (94838) and blocked B (95743). No file changes or memory writes occurred in this fresh session.

## Verified MCP results and continuation

Eight successful tool calls were verified from actual client events; no returned tool error:

| Order | Call | Actual result |
| --- | --- | --- |
| 1 | `memory_status` | Healthy schema 3; FTS5/current-v1; expected repository identity |
| 2 | `memory_search("tracked-state checkpoint")` | Truthful empty result |
| 3 | `memory_checkpoint(action="resume", task_id="p3b-tracked-checkpoint")` | `p3b-post-commit`, generation **3**, exact saved state; `tracked_state_verified=true` |
| 4 | `memory_search("checkpoint")` | Truthful empty result |
| 5–7 | `memory_search("compatibility", history_ids=…)` | Active v4; progressively verified superseded v3, v2 and v1 |
| 8 | `memory_search("frozen")` | Active continuity constraints |

Selected current records: **`p3b-checkpoint-policy-v4`**, **`p3b-continuity-constraints`**. Explicit history confirmed **v1 → v2 → v3 → v4**, with v1/v2/v3 superseded and excluded from active results. The full resume response matched the preflight response exactly; the checkpoint's stored commit matched actual HEAD. No compatibility bypass, reconciliation, source substitution or Markdown answer injection was needed. Status, resume and policy/history retrieval occurred before reading the report/source. The fresh agent did not fabricate an answer when its first literal queries missed.

The result records observable retrieval and source checking; it does not prove the task depended on memory or that memory is cheaper than ordinary repository/Git/notebook controls. The latest post-report checkpoint may be newer than generation 3 because committing status documentation changes HEAD; any such parent-operated reconciliation is distinguished from this live resume.

## Review findings and unchanged implementation

The fresh agent inspected the exact source/test diff, checked the public runtime integration, and ran existing tests only after inspection. It confirmed HEAD/index path-union sampling, raw-byte/absence hashing, post-read metadata checks, unchanged core runtime and unchanged pre-existing tests. Sampling remains non-atomic; untracked files and weak non-Git behavior remain documented limitations. This was a separate fresh-agent review, not external human review or proof of universal correctness.

**Fresh-agent finding, reproduced independently by the parent:** a legacy non-Git caller state containing `{"adapter_checkpoint_version":"ordinary user field"}` is interpreted as an envelope marker and rejected with `SchemaIncompatible`. Public core save/resume round-trips that exact state. The new adapter's legacy fallback does not cover this previously valid caller-key case. The existing passing test covers that key only inside a newly wrapped state. See [resume branch](../src/episodic_memory_codex/__init__.py#L214). This is a verified legacy compatibility edge; it does not affect the successful Git-bound generation-3 resume. A future correction must preserve malformed-envelope rejection and explicitly address legacy/envelope ambiguity, not simply relax all validation.

**Additional parent finding, reproduced without changing product code:** `configure()` fails with `FileExistsError` when `.codex/config.toml` already exists and is empty. Empty TOML is valid and contains no conflicting server entry, but the code chooses exclusive creation based on empty content rather than file existence. The empty file remains intact. See [setup helper](../src/episodic_memory_codex/__init__.py#L300). This does not block the already-configured real repository.

No repair was necessary to complete this bounded live verification, and neither finding was silently fixed. The smallest unambiguous next agent-written task is the empty-config setup case: preserve existing bytes/settings, append the server entry for an empty existing file, retain refusal of an existing server entry, and add behavioral tests. It requires a **separately authorized two-session maintenance run**. Legacy key classification should be tracked separately rather than broadening that task. No change is invented merely to satisfy an implementation checkbox.

## Actual tests, preservation and overhead

Commands executed by the fresh agent, as captured in its tool events:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_checkpoint*.py' -v
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 tests/run_offline.py
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py
git diff --check HEAD^ HEAD
git diff --exit-code HEAD --
```

Results: **22 focused tests passed in 3.691 s; all 289 passed in 17.483 s**, zero failures/errors/skips and network attempts 0. Historical verification exited 0 and its actual output matched preflight exactly: P2A–P2E-0 registrations, both independently rescored P2B stored runs and both P2D-O smokes preserved. No workload, labels, scoring, old test or frozen source was changed. Parent preflight commands used `PYTHONPATH=src python3 tests/run_offline.py` and the same historical helper. No third full-suite run was necessary after documentation-only reporting.

Measured from this one live session, including client/tool scheduling:

| Measurement | Observation |
| --- | --- |
| Search calls | 6; median **14.907 ms**, nearest-rank p95 **51.073 ms** (six mixed queries, not a benchmark) |
| Resume | **107.863 ms**, one sample |
| Active context | Empty: 252 bytes; v4: 1,182 bytes/1 record; constraints: 1,021 bytes/1 record |
| Tool text returned | **20,619 UTF-8 bytes** across eight calls; excludes protocol/scaffold overhead |
| Database | **135,168 bytes** when measured |
| Reported input tokens | **431,073**, including **375,040 cached**; subtraction gives 56,033 uncached |
| Reported output | **2,239** tokens; separate exposed reasoning-output counter 112 |
| Currency cost / adapter token attribution | **NOT_MEASURED** |

Cached input is not an additional input category. Repeated active results during predecessor traversal and two empty literal searches add overhead; no policy optimization was attempted. The large token aggregate includes normal client context, repeated context and repository review. It cannot be attributed wholesale to the adapter or converted into billing without evidence. Hidden reasoning was not collected; reasoning items were filtered while exposed usage counters were retained.

Raw prompts, filtered events, extracted test outputs, measurements and diagnostic receipts stay ignored under `.local/p3br-20261126/`. Event receipt SHA-256: **`b044b7950134a671592c73ccf6bbb17465f424238ea5040699e85076689f801c`**. Byte identity is not independent authentication. The one-off local invocation was `python3 .local/p3br-20261126/run_session.py`; it reused the established source-tree MCP setup and did not add a product harness. Reproducing the offline tests needs no model access. Another live run needs new authorization; this pass authorized exactly one.

## Acceptance disposition and stop

| Required distinction | Verdict |
| --- | --- |
| A. Offline repair correctness | Existing 22/289 checks PASS; newly reproduced legacy edge remains outside that coverage |
| B. Fresh-agent memory retrieval | VERIFIED through actual MCP results |
| C. Fresh-agent checkpoint continuity | VERIFIED; generation 3, exact state, no reconciliation needed |
| D. Fresh-agent independent code review | COMPLETED; source finding recorded and parent-reproduced |
| E. Fresh-agent implementation | **DID NOT OCCUR**; existing fix remains parent-engineered |

**P3B-R bounded verification is complete. Original P3B agent-written maintenance acceptance remains open.** The former usage-limit blocker was not encountered in this run, but that is not a promise about future quota. Exact next action: obtain separate authorization for two sessions on the reproduced empty-config setup defect if agent-written maintenance evidence is still required. No P3C, implementation work, scientific superiority claim, commercial-readiness claim or GitHub push follows from this report.

Only this report, README, AGENTS and the roadmap are updated for current status. The P3B report remains historical evidence. Routine local documentation commit follows the standing reporting workflow; reviewed code stays at the P3B implementation bytes. The final branch/HEAD, clean status and any parent-operated post-report checkpoint are returned after completion.

Final structural checks passed for the four documents: 72 local links, Markdown headings/fences, trailing whitespace/newlines and a narrow credential-literal scan. SHA-256 inventory comparison confirmed only the three intended existing status files changed; this report is the sole added file. All implementation, tests, historical reports and configuration retain their preflight bytes. `git diff --check` passed, and `git check-ignore` confirmed the actual memory database, session receipt and project-local config are excluded. No raw evidence is staged.
