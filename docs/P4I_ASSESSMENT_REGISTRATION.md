# P4I assessment registration v1

Registered 2026-12-03 (Australia/Perth), before integrated execution. Baseline:
`0b9291f826aec222eed96b402464812df3cfa8d4` on `research/episodic-memory-p2e`.
The 438-test baseline passed (26.012 s; no failures, errors, skips or network
audit attempts). Preserve the existing P4G report formatting edit exactly.

This is a bounded engineering assessment, not a model experiment, a new
research benchmark or authorization to launch an alpha. No production/test
edits, original memory writes/checkpoints/reset, package downloads, push or
automatic repair. P4C remains closed and P4D completed.

## Environment and fixture

Qualify only the observed macOS 27.0.1 arm64 local filesystem, Python 3.14.5,
SQLite 3.53.4 with verified FTS5. Python 3.12+ is the declared target, not a
tested version matrix. Use a clean local source copy at the reviewed commit,
a new standard-library venv without pip or system site packages, sanitized
process environment and the source-tree launcher. No Codex/model launch.
No wheel installation, Windows/Linux/network-filesystem qualification.

All fixtures and raw receipts stay under ignored `.local/p4i-20261203/`.
Create a new Git project `integrated-project`, with only predefined files:

- `requirements.txt`: `Do not exceed 50 ms for retry delay. Preserve negation.\n`
- `component.py`: `RETRY_CAP_MS = 50\n`
- `decisions.md`: contemporaneous notebook containing that requirement, its
  source path, `cap-v1`, and a separate durable rule to review changed source.
- `.gitignore`: `.local/` and `.codex/`.

Commit these as revision A. Inspect the actual files before reviewed writes.
MCP writes: `cap-v1` (requirement), `review-rule` (durable decision), `status-a`
(observation explicitly qualified by actual A). No oracle priority metadata.
Source references use actual Git revisions, never fabricated fingerprints.
Checkpoint `cp-a`, task `p4i-lifecycle`, generation 1, state
`{"phase":"source-reviewed","cap_ms":50,"note":"café"}`, pending
`["Review source transition"]`, selected `cap-v1` and `review-rule`.

After actual server exit and fresh-process resume, change the requirement and
constant to 25 ms; update the notebook with the explicit revision and `cap-v2`.
Commit actual revision B. Before supersession the old null-bound assertion
must still be retrievable with unverified freshness; checkpoint resume must
reject stale repository state. Review B, supersede `cap-v1` with `cap-v2`,
verify lineage, then save `cp-b` at expected generation 1 with cap 25 and
pending `["Owner retirement review"]`. Resume must reproduce state exactly.

## Frozen acceptance checks

| ID | Public operations and required observation |
| --- | --- |
| A | Clean source copy, isolated interpreter; `scripts/codex_memory.py setup --root FIXTURE --configure`; complete TOML, correct absolute launcher/interpreter/root, unrelated fixture setting preserved. No dependencies downloaded. Separate installation from development/testing. |
| B | Actual STDIO initialize, tools/list and status; exactly seven existing tools, no reset tool, correct correlation, P4F scope. Configured launcher holds idle lifetime lease; direct module alternative has only connection leases. Probe preview only against the alternative; never delete under a live process. EOF stops owned processes. Source edits require restart; do not infer running revision from project HEAD or server version. |
| C | All seven tools exercised; malformed arguments, invalid request ID and sensitive fixture content rejected without disclosure; subsequent ping/status succeeds. Discovery is checked against actual source declarations; runtime validation may be stricter than advertised schema. Existing request/response boundaries remain regression requirements. |
| D | Sessions A/B/C above, distinct processes, exact continuation and actual A/B revisions. Current search excludes superseded cap-v1; inspect/history expose original wording, direct lineage and source labels. No original store involved. |
| E | Literal misses (`What retry delays are currently required?`, plural `delays`, ID `cap-v2`, source-only `source-marker-iris`) versus exact `delay`; repeated exact query deterministic. Unknown ID resolved by inventory then inspect. Unchanged store pagination complete; active limit-1 page first examines superseded cap-v1, returns empty with continuation. Separate diagnostic inserts before/after cursor demonstrate no cross-page snapshot. Native bound-record fixture demonstrates match still means unverified truth. |
| F | Stop all fixture processes/connections, retain separate SQLite backup, confirm checkpointed layout. Preview leaves artifact identity/hash/logical contents unchanged. Fresh token plus quiescent attestation resets only four fixed store names. Source/config/notebook/backup unchanged. Explicit setup, fresh server, empty inventory, old ID/task rejection and new reviewed write succeed. |
| G | Disposable negatives: live configured server -> StorageBusy; stale token, missing attestation, nonempty WAL/recovery-needed layout -> refused with no removal; stale checkpoint -> StaleCheckpoint; foreign record -> ProjectMismatch without content; inventory/inspection undersized budgets -> BudgetExceeded. Reuse unchanged adversarial regressions for full bounds/path/race/partial-failure coverage. |
| H | Ordinary alternative: inspect source, notebook, `git log`/`git show` and scoped search. Recover both numeric decisions and revision history without memory. Measure actual command output bytes/time; no blinded or representative efficiency conclusion. |
| I | Count RPCs/tools, successful reviewed record/checkpoint writes, supersessions, inventory pages, explicit source/owner review steps; canonical tool-data and wire bytes, P4F incremental bytes, local round-trip and command time. Human/model/formation economic costs NOT_MEASURED. |
| J | Reproducible operator guide with all seven operations, manual source review, pagination, checkpoint and reset limitations. Document unsupported entry points and stopping conditions. |
| K | Final unchanged 438 tests, adapter suite, history/rescoring, all historical private manifests, original DB logical hash/integrity/FKs, config hash, pre-existing diff, source/test hashes, compilation, docs links and whitespace. |

Additional diagnostics use separate new roots: `operational-project` for
stale-token/recovery-layout checks, `inspection-project` for native foreign,
fingerprint-bound, oversized/sensitive and between-page records, and
`runtime-copy` for disposable source-reload observations. Any scripted source
change there is an explicitly labelled runtime-identity diagnostic, not a
production patch. Do not copy original memory data into fixtures.

## Evidence, limits and decision rules

Record exact argv, exit codes, actual process IDs, request/response bodies
(synthetic only), revisions, elapsed times, bytes and assertion outcomes in
append-only per-run local receipts. Hash registration and diagnostic scripts
before execution. Preserve failed attempts; label harness corrections and
post-hoc checks separately without changing these acceptance criteria.
Maximum 120 tool calls and 20 owned server launches per integrated attempt;
10-second response and 30-second subprocess deadlines; no retries around a
safety refusal. No uncontrolled stress test or original-process termination.

Stop on an unexplained baseline discrepancy, original-state change,
destructive safety failure or production defect; retain evidence and propose
bounded review/repair without implementing it. A harness mismatch may be
corrected with its first receipt retained and a fresh fixture, clearly labelled.
Expected documented limitations are not new defects. Never recast an actual
mandatory failure as a limitation to obtain a pass.

GO requires all mandatory checks within a fully specified scope. CONDITIONAL
GO permits the verified workflow only subject to named operational conditions
before a separately authorized launch. Mandatory reliability, destructive
safety, installation or operational failure means NO GO; missing essential
observations means INSUFFICIENT EVIDENCE. Representative workflow value stays
INSUFFICIENT EVIDENCE. Technical readiness cannot establish human adherence,
agent success, model efficiency, commercial value or production readiness.
