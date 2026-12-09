# P5B — supervised Click session result

2026-12-08 Australia/Perth. **Implementation PARTIAL: frozen acceptance
22/23; formatting and default regression pass.** The owner explicitly accepted
unverified client-isolation controls for this supervised session. No new
account, paid API fallback, push, publication or second session was used.

The single fresh Codex session had thread ID
`01a251df-8f3e-7872-bab6-7677a90f4c39`, local PID 96971, and elapsed
116.165 seconds. Client `codex-cli 0.174.0-alpha.17` reported a ChatGPT login.
It exited 0. Reported turn usage: 420,379 input tokens (394,496 cached),
4,492 output tokens, 737 reasoning-output tokens; token accounting categories
are the client-reported fields, not independently verified billing. Provider
retries, cost and remote cancellation are **NOT_MEASURED**.

The session made three MCP tool calls through the guard. The local shared
counter limited calls through cooperating guard processes to eight and its
allowlist rejected write/checkpoint operations. It does not establish a bound
on direct bypass, other servers or connectors. Client events were intentionally
reduced to event types for privacy; the tool names, outputs and final agent
message were not retained. Therefore actual retrieval of the approved record,
its influence on a decision and memory usefulness are **NOT MEASURED**. No
claim of cross-session memory value or savings follows from the call count.

The agent modified only `src/click/formatting.py`, `tests/test_formatting.py`,
`docs/documentation.md` and `CHANGES.md` in the approved Click checkout, pinned
HEAD `08b803cf32ceb2ae6a772c62d5da42757a897d44`. The patch adds a local opt-in
`preserve_newlines` mode, keeps default and raw paragraph paths, and adds two
focused tests. It is an uncommitted local patch, not an upstream-accepted API.
The frozen oracle remains unchanged, SHA-256
`513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883`.

Independent verification from the Click checkout, Python 3.14.5 with
`PYTHONDONTWRITEBYTECODE=1` and `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`:

```sh
.venv/bin/python -m pytest -p no:cacheprovider -q /Users/swapy/Developer/episodic-memory/.local/p5b-20261205/test_acceptance_v1.py -c pyproject.toml
.venv/bin/python -m pytest -p no:cacheprovider -q tests/test_formatting.py
.venv/bin/python -m pytest -p no:cacheprovider -q -ra
```

- Frozen acceptance: **22 passed, 1 failed**. The failing width-60 command
  case requires the literal line `  Two three four five six seven eight nine ten eleven twelve.`
  which measures **61 columns** including indentation. The implementation wraps
  it to respect the 60-column width. The frozen expected output conflicts with
  the stated width behavior; neither the oracle nor implementation was changed
  to hide the contradiction. Owner-approved prospective correction is needed.
- Existing formatting suite plus the two new tests: **49 passed**.
- Default suite: **2,629 passed, 25 skipped, 1 xfailed, 31,000 deselected**.
  Skip and deselection reasons match the earlier baseline; stress cases and
  other platforms were not tested. Default test exit 0, 2.65 seconds.

The session used `--ignore-user-config`, `--ephemeral`, disabled apps and
browser use, and workspace-write sandboxing; client-wide private read isolation
and complete connector confinement were not established. The owner explicitly
accepted this uncertainty for the session. No automatic second launch occurred.
The separate Click memory record was not rewritten; no checkpoint or reset was
authorized. The original P4G/P4I user edits, original runtime and frozen
historical artifacts remain outside the Click patch.

Next action: review and explicitly approve a versioned oracle correction
that expects the last word on a second line, or choose another resolution.
Do not silently change frozen v1 or declare 23/23 success. The owner may then
authorize the bounded follow-up needed to complete verification.
