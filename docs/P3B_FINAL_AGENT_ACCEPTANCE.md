# P3B-FINAL — agent-written maintenance acceptance

2026-11-27, Australia/Perth. **P3B AGENT-WRITTEN MAINTENANCE ACCEPTANCE PASSED.** Two actual independent Codex processes used the existing project MCP server; the second retrieved the first's memory/checkpoint before writing tests and the repair. This is evidence for one maintenance task, not scientific superiority, memory necessity, cost savings or general production readiness. No P3C or push.

Branch: `research/episodic-memory-p2e`. Initial clean HEAD/P3B-R commit: `e6152837e5fe8eab125a4a3cd407f66af3acf50b`; P3B implementation: `aa5228665b78024b4dc326aaa870b2c8692b2080`. No initial untracked files reported. Read AGENTS, README, [P3B](P3B_REAL_REPOSITORY_ACCEPTANCE.md), [P3B-R](P3B_R_LIVE_ACCEPTANCE.md), adapter/compatibility implementation, launcher and regression tests. Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64; authenticated ChatGPT Codex CLI `0.169.0-alpha.11.1`. Preflight MCP status reported healthy schema 3, FTS5/current-v1; the project-local launcher/root matched configuration.

## Defect and exact repair

Parent and Session A independently reproduced `FileExistsError` through public `configure()` in disposable repository-local directories: valid existing zero-byte `.codex/config.toml` chose exclusive creation because the old code tested content truthiness. Original bytes remained intact. No new memory database was created for these probes.

Session B changed only [configure()](../src/episodic_memory_codex/__init__.py): remember `path.exists()` separately from content; open existing files with `r+`, missing files with exclusive `x`, and seek to EOF before writing. Existing validation, parser, symlink checks and explicit duplicate-server refusal remain. Existing empty and missing files now both receive valid TOML. Unrelated UTF-8/CRLF bytes remain an exact prefix. Repeated setup raises `InvalidInput` without mutation; it is explicit conflict, not idempotent success.

The new [ten public-behavior tests](../tests/test_codex_config.py) cover empty/missing configuration, unrelated settings and byte preservation, existing entry/repeat conflict, malformed TOML/duplicate headings, non-extensible inline TOML, directory/file symlinks, and injected write-open denial. Parent separately observed real mode-0400 permission denial without changed bytes. Partial writes after successful open, power loss and hostile concurrent path replacement are not established by this repair. No atomic-write or universal configuration-safety claim is made.

Only three deliverables change: adapter setup helper, new configuration test file, this report. The latest explicit instruction to stage only fix/tests/report takes precedence over the earlier general README-update workflow; earlier status documents remain historical, with this report recording closure. No SQLite, retrieval, compatibility, dependency or schema changes.

## Actual sessions and continuity

| Evidence | Session A | Session B |
| --- | --- | --- |
| PID | 69764 | 89586 |
| Thread | `01a21c43-87f8-7da3-a381-57c3cdb53707` | `01a21c82-8f2e-7962-aeef-0602d7534eb2` |
| Start Unix seconds | 1795770517.26849 | 1795774648.0847712 |
| Finish Unix seconds | 1795770584.522788 | 1795774748.237333 |
| Exit / elapsed | 0 / 67.254 s | 0 / 100.153 s |
| Source changes | None; all 142 initial tracked hashes unchanged | Tests first, then source fix |

A fully exited before B started. Each used a new `codex exec --ephemeral` process with the actual existing project STDIO server, workspace-write sandbox, scoped memory-write approvals and a finite timeout (240/600 seconds). B's prompt supplied task ID and implementation/authorization instructions, not saved memory wording or A's conversation. No automatic retry, API fallback, global configuration change or hidden reasoning collection. These were the two authorized live sessions; ordinary repository tools remained available.

A called `memory_status`, queried active/history records, inspected code, reproduced the defect and saved reviewed requirement **`p3b-final-config-repair-requirement-v1`**. It saved task **`p3b-final-config-repair`**, checkpoint **`p3b-final-config-repair-session-a-v1`**, **generation 1**, expected generation 0, then read it back. Selected IDs: that requirement, `p3b-continuity-constraints`, `p3b-checkpoint-policy-v4`. State recorded reproduction, source references, initial revision, reviewed requirements and pending implementation. Only bounded decisions/state were written, not transcripts or source files.

B's recorded completed events prove the order (zero-based indices in retained events):

| Event | Observable result |
| --- | --- |
| 4 | `memory_status`: healthy schema 3 |
| 6 | `memory_checkpoint(resume, p3b-final-config-repair)`: exact A readback, generation 1, `tracked_state_verified=true` |
| 8 | `memory_search("configure episodic_memory checkpoint", history_ids=["p3b-checkpoint-policy-v3"], byte_budget=8000)`: active task requirement and explicitly superseded v3 |
| Before edit | Git/source inspection; v4 recognized as current, v3 historical; current authorization governs older phase-stop text |
| 15 | Agent added regression test file |
| 19 | New tests against unchanged original source: 9 passed, 1 error (`FileExistsError`), exit 1 |
| 22 | Agent modified `configure()` |
| 24 | Same ten tests passed |
| 26 | Complete 299-test offline suite passed |

No compatibility bypass or reconciliation was necessary for B's resume. A's returned selected records included current v4; B's explicit history returned superseded v3. File-change events and source/test SHA-256 comparison establish that the parent did not author or subsequently alter B's implementation. The parent independently reviewed both files and reran tests. This is separate agent/controller verification, not external human review.

## Verification commands and results

From the repository root, parent commands:

```sh
PYTHONPATH=src python3 tests/run_offline.py
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_*.py' -v
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py
cmp .local/p3b-final-20261127/baseline-history.log .local/p3b-final-20261127/final-history.log
python3 -m compileall -q src/episodic_memory_codex tests/test_codex_config.py
git diff --check
```

| Run | Observed output |
| --- | --- |
| Parent preflight full | 289 tests, 17.719 s, OK, network attempts 0 |
| B new tests before fix | 10 tests, 0.005 s, FAILED (errors=1); expected original defect |
| B new tests after fix | 10 tests, 0.005 s, OK |
| B full regression | 299 tests, 18.388 s, OK, network attempts 0 |
| Parent focused adapter/config/checkpoints | 59 tests, 4.644 s, OK |
| Parent full regression | 299 tests, 17.618 s, OK, network attempts 0 |
| Historical verifier / output comparison | Exit 0 / identical |
| Compile / whitespace | Exit 0 / exit 0 |

All successful suites have zero failures/errors/skips. B's exact test commands used `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_config.py' -v` and `PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=src python3 tests/run_offline.py`. Its final diff inspection ended with `git diff --no-index --check /dev/null tests/test_codex_config.py`, exit 1 for a new differing file, with no whitespace diagnostics. Parent's first inline independent probe had a non-ASCII bytes-literal syntax error before execution; the corrected probe passed. Neither is an unresolved product-test failure.

The existing historical verifier used repository APIs and stored artifacts: P2A/P2B/P2D-O/P2D-W/P2E-0 registrations unchanged; both P2B runs independently rescored (128 rows, five verified files, 256 timing samples each), both four-case P2D-O smokes preserved. No campaign was rerun. Initial SHA inventory confirms **141 of 142 existing tracked files byte-identical**, with only the intended adapter helper changed; every old test, compatibility module and historical artifact is preserved.

Live config SHA-256 remained `484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`. No global configuration, credentials or private repository content was changed. Databases, prompts and raw evidence remain ignored under local storage. Four local report links, Markdown structure, final new-file inventory and a narrow credential-literal scan passed; the scan is not a complete secret detector. Ignore checks passed for the real config, database and both session receipts. Only reviewed deliverables are staged; no raw session content is included.

## Measured overhead and evidence retention

| Measurement | A | B |
| --- | --- | --- |
| MCP calls / failures | 17 / 0 | 3 / 0 |
| Searches / empty results | 13 / 10 | 1 / 0 |
| Search median / nearest-rank p95 | 43.987 / 68.910 ms | 27.341 / 27.341 ms (one sample) |
| Checkpoint save / resume | 109.882 / 90.055 ms | No save / 111.739 ms |
| Returned tool text UTF-8 bytes | 23,842 | 12,494 |
| Active search context bytes | 252 empty; 1,182 or 1,952 nonempty | 1,179 |
| Reported input tokens | 281,540 | 499,381 |
| Included cached input tokens | 262,784 | 454,016 |
| Output tokens | 2,139 | 2,855 |
| Separate exposed reasoning-output counter | 27 | 138 |
| Retries | 0 | 0 |

Latencies are observed client tool durations, including scheduling, not a performance benchmark. The repeated searches and ten empty A results were inefficient; they are not hidden or rerun away. Cached tokens are a subset of input, not additional input. Total input 780,921 includes 716,800 cached; total output 4,994. These totals include repository inspection, client context and repeated context, and cannot be attributed wholly to memory. Currency cost and marginal adapter-token attribution: **NOT_MEASURED**. No extra model sessions were run to improve metrics.

Private receipts are in `.local/p3b-final-20261127/`: `before.json`, `original-reproduction.json`, preflight/final history and test logs, `session-{a,b}.events.json`, invocation receipts, `verified-acceptance.json`, extracted red/green/full test outputs, `independent-behavior.json`, and agent-authorship hashes. One-off invocation: `python3 .local/p3b-final-20261127/run_session.py a` then `b`; repeating a live run needs new authorization. Event receipt SHA-256 values: A `f9041c34645733dd7563ecbd667165057e12a54d1729a29497240d591f75967f`; B `cfa4c2e4cc32dbb8cfcfc74296bbb8d5b640615daa3418e629d44c49d89e83e0`. Hashes establish byte identity, not independent authenticity. Local raw evidence is intentionally not published.

## Gate disposition and next action

| Gate | Result / evidence |
| --- | --- |
| A: original 289 tests | PASS — unchanged, included in 299 |
| B: defect reproduction | PASS — parent/A probes and B red test |
| C: A real MCP | PASS — recorded tool calls/results |
| D: A memory/checkpoint | PASS — reviewed requirement and generation 1 |
| E: A terminated | PASS — exit 0 before distinct B start |
| F: B resumed | PASS — exact checkpoint round trip |
| G: B active memory before edits | PASS — event 8 precedes 15/22 |
| H: B authored repair | PASS — source file-change event and retained hash |
| I: behavioral regressions | PASS — ten new public-behavior tests |
| J: full suite | PASS — agent and parent 299 |
| K: historical preservation | PASS — identical verifier outputs and source inventory |
| L: config/security isolation | PASS — tested rejection/preservation, unchanged live config; limits above |
| M: exact evidence | PASS — ignored receipts, tool results and test outputs retained |
| N: scope isolation | PASS — only reviewed setup fix, new tests and this report |

**OPEN — HIGH PRIORITY — LEGACY COMPATIBILITY:** legacy caller state containing `adapter_checkpoint_version` can be misclassified as an internal envelope and rejected with `SchemaIncompatible`. P3B-R reproduced this independently. It is not fixed here. The next targeted repair requires separate authorization and must distinguish legitimate legacy state from versioned envelopes while retaining malformed-envelope rejection.

One local commit follows staged review, with its exact SHA and clean status returned after creation. No remote push. A parent-operated post-commit checkpoint may record reviewed completion against the new revision; it is distinct from the demonstrated A-to-B generation-1 continuation and is not another agent session. Stop after P3B-FINAL; no P3C or automatic follow-on implementation.
