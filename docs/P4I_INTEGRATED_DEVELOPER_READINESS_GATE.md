\

# P4I — integrated developer usability and alpha readiness gate

2026-12-03, Australia/Perth. **CONDITIONAL GO** for a separately authorized,
supervised, single-user private developer alpha on the tested local macOS
environment, using disposable or sanitized data and the reviewed source-tree
launcher. The integrated workflow passed **54/54 registered assertions**;
all **438 existing offline tests** remain unchanged and pass. No new
implementation defect or destructive safety failure was observed in these
checks. Operational restrictions below are mandatory, not proof of safety
outside this scope.

**No alpha was launched.** Representative developer value, agent success,
model efficiency, economic savings and commercial value remain **INSUFFICIENT
EVIDENCE**. Production readiness is not established. No production code or
existing test changed; no original memory write, checkpoint, maintenance,
process restart, push, release, model experiment or automatic next phase.

## Baseline and registration

Branch `research/episodic-memory-p2e`; initial HEAD and reviewed P4H completion
commit **`0b9291f826aec222eed96b402464812df3cfa8d4`**, `feat(maintenance): add
owner-confirmed project memory reset`. Inventoried 169 tracked files, including
37 files under `tests/`. The worktree was explicitly **not clean**:
`docs/P4G_MEMORY_INVENTORY_AND_INSPECTION.md` had pre-existing formatting edits.
Its complete bytes and Git diff were preserved exactly and excluded from this
phase's commit. No other initial tracked/untracked change was present; ignored
configuration, original memory, historical receipts and showcase data remain
local. No unrelated cleanup, stash or reset occurred.

Read AGENTS, README, P4E/P4F/P4G/P4H reports, P3A integration and relevant
checkpoint/configuration/transport reports, actual adapter, inspection,
coordination, reset, compatibility, transport and regression interfaces. P4C
remains closed and P4D completed. Required original MCP status/search calls
reported healthy schema 3 / FTS5, but still returned pre-P4F response shapes.
Original loaded revision/PID were not exposed; nothing was invented from the
selected project's HEAD.

The [prospective registration](P4I_ASSESSMENT_REGISTRATION.md) froze criteria
A–K, exact synthetic source transitions, operations, failures, budgets and
decision rules before integrated execution. SHA-256:
**`7a030d893a20799c28b52072bf94230e9922a99030678ea5ef2e78665c4be157`**.
The ignored assessment script was also frozen first, SHA-256
**`5222c29b96291a879238f8ee8458123c8b9bee1cd432bfb8b0cb905744a91a72`**.
Both hashes reverified unchanged. There was one integration attempt, `run-01`,
with no failed attempt, script correction or post-hoc criterion change.
Resource aggregation and documentation checks followed execution; they did
not select a new acceptance threshold. This is a synthetic engineering
fixture, not an authentic new coding episode or research benchmark.

## Environment and fresh installation

Observed Python 3.14.5, SQLite 3.53.4, working FTS5, macOS 27.0.1 arm64 and the
local filesystem. Python 3.12+ remains the declared requirement, not a tested
matrix. POSIX directory/no-follow operations, `flock`, byte-range locking and
directory-relative unlink worked in this environment. Other operating systems,
versions, ACL arrangements, hostile same-user mutation and network mounts
were not qualified.

Created a clean **local clone without object hardlinks**, checked out the exact
P4H commit detached, and confirmed clean status before and after assessment.
Created a stdlib venv using `--without-pip`; its probe found neither pip nor
setuptools and verified FTS5. Ran the checkout's absolute source launcher from
outside that checkout with a sanitized environment and no `PYTHONPATH` for
the configured launcher. No package or external service was needed. This
verifies source-checkout execution, **not wheel/package installation**.

The fixture's `setup --configure` preserved its unrelated TOML setting and
generated the exact venv interpreter, absolute reviewed launcher, selected
root/cwd, `required=true` and 15-second tool timeout. The project ID matched
the absolute-root hash convention, with fixed `.local/episodic-memory/memory.db`
storage. Git, a trusted project and owner shutdown responsibility are additional
operating prerequisites; authentication/model access is unnecessary for this
offline smoke check. No live Codex host/client behavior was newly tested.

Existing README and phase reports describe the pieces but do not supply a
single complete installation-to-retirement procedure. P3A's five-tool and
HEAD-only descriptions are dated historical evidence, not current instructions.
The new [operator guide](PRIVATE_ALPHA_OPERATOR_GUIDE.md) consolidates current
seven-tool behavior, source execution, reload, limits, review, shutdown,
refusal handling and explicit reinitialization. This is the justified
documentation correction; old reports and the user's P4G edit are untouched.

## Runtime identity and public interface evidence

Actual child PIDs in launch order:

| Session / probe           |   PID | Observation                                                             |
| ------------------------- | ----: | ----------------------------------------------------------------------- |
| A                         | 94160 | Seven-tool discovery, fresh formation/checkpoint, configured idle lease |
| B                         | 94170 | Fresh inventory/search/inspection and exact continuation                |
| C                         | 94183 | Changed-source rejection, reviewed supersession/new checkpoint          |
| Inspection                | 94206 | Historical discovery, pagination, budget failures                       |
| Reinitialized             | 94213 | Empty health, old data absent, new reviewed write                       |
| Alternative launcher      | 94219 | Idle direct module permits preview; no deletion attempted               |
| Native diagnostic fixture | 94231 | Bound record, foreign reference, page mutation and response guard       |
| Before source reload      | 94235 | Disposable edited source does not change imported process               |
| After source reload       | 94238 | New process sees the disposable source marker                           |

These are controller-observed OS PIDs, not public MCP fields or model sessions.
Every owned server exited successfully on stdin EOF, with no trailing stdout
or stderr. The configured launcher rejected reset preview with `StorageBusy`
while idle. The direct module's idle preview succeeded, confirming the known
absence of a lifetime lease; current adapter connections still cooperate.
No destructive operation was attempted under that alternative process.

For the registered reload probe, a **separate disposable copy** had one notice
literal marked; the old process retained its original response, while a new
one returned the marker. The reviewed clean checkout and production source
were unchanged. Restart and rediscovery are required after updates. Neither
`serverInfo.version=1.0.0` nor the selected project's fingerprint identifies
the running adapter revision. The original connected server remains older;
it cannot be assumed suitable for the proposed alpha without separately
authorized operator restart/verification.

`tools/list` exactly matched all seven current source declarations. Every
successful tool response retained unverified truth/freshness scope and stayed
within the existing total cap. Correlation IDs were preserved; malformed
boolean ID produced exact `-32600`/`invalid_request` with null ID and a
subsequent ping succeeded. Bad inventory bounds/unreviewed writes were rejected.
Foreign exact-ID lookup returned `ProjectMismatch` without foreign content;
a synthetic credential-shaped native record was withheld by the response
guard, followed by successful health. The guard is not comprehensive secret
detection. No `memory_reset` MCP tool exists.

Discovery is accurate at its advertised level but not exhaustive: several
string byte ceilings and checkpoint-save required fields are enforced by
runtime code rather than fully expressed in JSON Schema. Treat the operator
guide plus schemas as the public operating contract; schema acceptance alone
does not promise runtime success. Payload-free typed errors also mean the
owner needs contextual guidance to diagnose a refusal.

## Complete lifecycle and retirement evidence

The synthetic project was `.local/p4i-20261203/run-01/integrated-project`.
Actual fixture revision A:
**`f3c0db52bed91bc0b39fcdcda454f8dd1c2a0945`**. Requirement: “Do not exceed
50 ms for retry delay. Preserve negation.” `component.py` and a contemporaneous
`decisions.md` carried the same information. Session A recorded `cap-v1`, a
separate durable `review-rule`, and explicitly historical `status-a`.
Source labels contained actual A and a source-only marker. It saved `cp-a`,
generation 1, selected cap/rule IDs, pending review, and exact Unicode caller
state `{"phase":"source-reviewed","cap_ms":50,"note":"café"}`.

Session B recovered the known requirement by `delay`, inspected its exact
label and resumed identical state/pending steps with tracked-state verification.
After B exited, the predefined source/notebook change was committed as actual
revision B **`30baba94697565d7b22a45c58b55d3983146e9f1`**, revising 50 to 25 ms.
Session C still retrieved the old null-bound assertion with `stale=false` and
unverified scope; old resume correctly returned `StaleCheckpoint`. After
reading changed source it explicitly superseded cap-v1 with cap-v2, preserving
negation and source revision. Search returned only cap-v2, while history and
inspection exposed both directions of lineage. `cp-b`, generation 2, resumed
exact cap-25 state and `Owner retirement review` pending steps. No files were
restored or stale checks bypassed. `status-a` remains a dated observation,
not a falsely updated claim of current status.

Separate inventory scans discovered all four records and active/superseded/
provisional filters. The full logical dump, including events, supersessions
and checkpoints, was identical before and after inspection. Source labels
remain opaque and truth remains unverified even when a native diagnostic
record's fingerprint matches actual HEAD.

After every fixture process/connection was closed, the checkpointed main file
was copied to a separately identified synthetic backup outside the deletion
namespace. Preview observed exactly an empty WAL, 32768-byte SHM and 110592-byte
main DB. Their identities and hashes, plus logical contents, were unchanged
by preview. Fresh target-bound confirmation with owner quiescence completed
reset: the three confirmed paths were removed in sidecar-first order and all
four possible active artifact names were absent. Source, notebook, config
and backup bytes were unchanged. Separate public setup and a fresh server
verified healthy empty inventory, old exact-ID/task rejection (`InvalidInput`
for the now-missing task episode), and successful new reviewed formation.

| Retained backup observation                     | Value                                                              |
| ----------------------------------------------- | ------------------------------------------------------------------ |
| Events / records / supersessions / checkpoints  | 4 / 4 / 1 / 2                                                      |
| Main backup SHA-256                             | `aa2c4b8dd1feceffb403caf728e4e72e1cbb0b38a75be958b2eb61c9fb778cdd` |
| Logical dump SHA-256                            | `c3b5eb533746a5a6f1ba4b9a1332ca183a3efb91de37de881d81fbe885669422` |
| Preview / confirmed reset local subprocess time | 51.847 / 52.286 ms                                                 |

Supersession preserves history; reset removes selected active paths; independent
copies remain. No secure erasure, multi-unlink atomicity, universal concurrency
safety or process/power-loss durability was established by this workflow.
Owners must coordinate uncooperative readers and trusted paths. A valid token
is target binding, not human authentication.

## Negative scenarios, retrieval and usability

| Registered condition                                      | New integration outcome                                                                                              |
| --------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Cooperating server active                                 | Preview refused `StorageBusy`; no removals                                                                           |
| Obsolete token after reviewed write                       | Refused `InvalidInput`; artifact identities/bytes unchanged                                                          |
| Confirmation without quiescence                           | Refused `InvalidInput`; no removals                                                                                  |
| Synthetic nonempty WAL / unsupported layout               | Preview refused `InvalidInput`; layout retained unchanged for review, not repaired; not a new OS-crash recovery test |
| Stale Git checkpoint                                      | `StaleCheckpoint`, followed by explicit review/new generation                                                        |
| Foreign-project exact inspection                          | `ProjectMismatch`; no foreign body/source exposed                                                                    |
| Inventory and inspection at insufficient 1024-byte budget | `BudgetExceeded`, no partial success; subsequent calls work                                                          |
| Empty active page with continuation                       | First examined cap-v1 is superseded; empty page correctly continues                                                  |
| Alternative launcher                                      | Idle preview permitted, no lifetime exclusion claim and no deletion                                                  |
| Source-label/ID/plural/full-question search               | Four literal misses; exact `delay` succeeds deterministically                                                        |
| Between-page insertion                                    | Insert before boundary is absent from continuation; later insert appears; no cross-page snapshot                     |
| Sensitive native response                                 | Payload-free `InvalidInput`; subsequent status succeeds                                                              |

The four miss probes were registered contrasts, not outcome-adaptive query
optimization. They require additional inspection/source work, not semantic
inference. Two repeated exact queries returned identical data. The separate
bound-record fixture demonstrates only HEAD equality with unverified semantics.
Inventory solved unknown-ID discovery, not relevance ranking or factual
verification. Large native records can still exceed maximum response/work
bounds; unchanged regression tests cover exact cap boundaries, 100-label
overflow, path/race/partial-failure behavior and transient write failures.

At limit 1, each of all/active/superseded/provisional scans required **four
calls**, returning respectively 4/3/1/0 records. Empty filtered pages are
normal, even when there are no matching records anywhere. This deliberately
small page exercises the contract, not default-limit efficiency; a default
page held the whole initial three-record corpus. No general throughput or
scaling conclusion follows. Sparse filtering, repeated schema validation,
opaque source review, notebook duplication and manual supersession impose
real operating steps. No evidence here measures whether a human or agent
consistently performs them.

## Ordinary control and measured resources

The ordinary alternative used the **same contemporaneous notebook and source**,
without suppressing Git or adding hindsight labels. Three actual commands:
`git log --format=%H\ %s -- requirements.txt` (one format argument),
`git show <actual-A>:requirements.txt`, and
`git grep -n -e 50 -e 25 -e Review -- requirements.txt component.py decisions.md`.
They recovered the original 50 ms requirement, current 25 ms constraint,
negation, durable review rule and both commits. Their combined output was
**941 bytes**, with **28.477 ms** summed local command time. Exact argv/output
are retained in the receipt. Source-informed paths/search terms make this an
unblinded operational illustration, not a fair timed memory-versus-agent trial.
Three command invocations plus reading/interpreting their output are required;
that human time and initial discovery effort were **NOT_MEASURED**.

All measurements below come from the single registered attempt, including
negative diagnostics. Canonical tool-data bytes and MCP wire bytes differ.

| Public tool |  Calls | Expected tool errors | Data bytes | P4F incremental bytes | Summed round-trip ms |
| ----------- | -----: | -------------------: | ---------: | --------------------: | -------------------: |
| Status      |      7 |                    0 |       5346 |                  3239 |               75.103 |
| Search      |     10 |                    0 |      14691 |                  5691 |              106.769 |
| Record      |      6 |                    1 |       6062 |                  2607 |               24.348 |
| Supersede   |      1 |                    0 |       1218 |                   519 |                2.290 |
| Checkpoint  |      6 |                    2 |       7267 |                  2222 |              215.475 |
| Inventory   |     24 |                    2 |      22132 |                 10805 |               63.461 |
| Inspect     |      7 |                    4 |       4709 |                  1561 |               14.992 |
| **Total**   | **61** |                **9** |  **61425** |             **26644** |          **502.437** |

52 successful tool calls; nine deliberate typed tool failures; separately one
malformed-ID protocol error. The nine server launches produced 73 total RPCs
(including initialize/discovery/ping), 78439 response-wire bytes and 13035
request bytes. Summed RPC time was 835.300 ms; median 8.773 ms, with startup,
Git and transport work included. Search contexts totaled 4278 bytes. No byte
value is a token or savings estimate. P4F increment includes its field key
and punctuation, computed by removing only that field before reserialization.

The central lifecycle/inspection/retirement sequence used five processes,
50 tool calls, 58 RPCs, 52488 tool-data bytes and 22109 scope bytes; the other
11 tool calls are explicitly separated operational/reload/native diagnostics.
Six successful reviewed record/supersession writes occurred overall: four
before retirement, one after explicit reinitialization, one separate token-
invalidation write. Two reviewed checkpoint saves bring persisted reviewed
MCP writes to eight. Six additional **native diagnostic fixture** records
are not user MCP formation or authentic historical evidence.

Five setup commands across all fixtures totaled 220.296 ms; first integrated
setup/configure was 44.661 ms. Eight maintenance commands, including deliberate
refusals, totaled 384.657 ms. Two recorded source-review command bundles read
requirements/component/notebook at A and B (211/344 bytes, 2.431/1.895 ms).
These are scripted reads, **not a measured count of human cognitive review
steps**. The operator procedure requires at least five review handoffs:
select/trust setup; review/sanitize formation; reconcile changed source;
stop users/review backup and preview; inspect retirement and separately
approve reinitialization. That is a prescribed checklist, not observed human
adherence. Human elapsed review time, DB-only operation timing, original
formation cost, model input/output tokens and model cost are **NOT_MEASURED**.
Local command totals do not include comprehension or establish productivity.

## Acceptance traceability and regression evidence

| Registration | New observed evidence / unchanged regression support                                                     | Result                                    |
| ------------ | -------------------------------------------------------------------------------------------------------- | ----------------------------------------- |
| A            | Clean detached clone; isolated venv/FTS5; real setup/config; existing config atomic suite                | Pass within source-execution scope        |
| B            | Nine PIDs/EOF exits; idle configured refusal, direct-module preview, isolated reload marker              | Pass with mandatory launcher/restart rule |
| C            | Exact seven declarations; all tools used; IDs/errors/response guard; request-ID/adapter/freshness suites | Pass within existing protocol bounds      |
| D            | Actual A/B commits, three sessions, exact state, stale refusal, explicit lineage/new checkpoint          | Pass                                      |
| E            | Four misses/exact repeat, inventory discovery/filter/cursor mutation, native bound assertion             | Pass; literal limitations retained        |
| F            | Unchanged preview, exact active removal, preserved copy/config/source, explicit empty setup/new write    | Pass in stopped/checkpointed scope        |
| G            | Above negative table; 22 unchanged owner-reset and 23 inspection regressions                             | Pass; refusal is expected safe behavior   |
| H            | Three ordinary commands recover same decisions without memory                                            | Pass; no memory-benefit claim             |
| I            | Complete RPC/command receipts and exact bytes/times; missing human/inference costs explicit              | Pass for observable scope                 |
| J            | Consolidated operator guide, reviewed against source and observed workflow                               | Pass; no live-client claim                |
| K            | Unchanged suites, hashes, manifests, integrity, registration and structural checks                       | Pass                                      |

Commands were executed from the repository root unless the captured argv/cwd
states otherwise. Private helpers/receipts are under `.local/p4i-20261203/`:

```sh
git status --short
git log -3 --format='%H %s'
git branch --show-current
PYTHONPATH=src python3 tests/run_offline.py > .local/p4i-20261203/baseline-tests.log 2>&1
python3 -m py_compile .local/p4i-20261203/assess.py
python3 .local/p4i-20261203/assess.py run-01 > .local/p4i-20261203/run-01.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4i-20261203/history.log
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex*.py' -v > .local/p4i-20261203/adapter-tests.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p4i-20261203/full-tests.log 2>&1
python3 .local/p4i-20261203/verify.py > .local/p4i-20261203/preservation.json
python3 -m compileall -q src tests scripts
python3 .local/p4i-20261203/check_docs.py > .local/p4i-20261203/docs-check.json
git diff --check
```

| Run                               | Exact observed result                                                                                                  |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------- |
| Initial full suite                | 438 passed, 26.012 s; zero failures/errors/skips; network audit attempts 0                                             |
| Registered integration            | 54 assertions pass; 61 tool calls / 9 owned processes; first attempt                                                   |
| Adapter/STDIO suite               | 180 passed, 11.095 s; zero failures/errors/skips                                                                       |
| Final full suite                  | 438 passed, 25.437 s; zero failures/errors/skips; network audit attempts 0                                             |
| Historical registration/rescoring | Exit 0, output byte-identical to P4H                                                                                   |
| Private historical manifests      | 1266 entries across 11 completion manifests verified                                                                   |
| Preservation                      | All original source/tests unchanged; original DB/config and pre-existing P4G diff match                                |
| Compilation/docs/whitespace       | Compilation and diff checks exit 0; 78 local links resolve, fences balanced, nine shell blocks parse without execution |

No new tests were added; the ignored integration helper is assessment evidence,
not a production feature or extension of the 438-test count. Subprocess
deadlines were 10 seconds per response / 30 seconds per command. Observed
61/120 tool and 9/20 process caps were respected. The offline test runner's
network audit count is a test-runner observation, not a claim of OS-wide
network sandboxing for every child. No network/model command, dependency
installation or remote action occurred in this assessment.

## Historical and original-state preservation

Original configuration SHA-256:
`484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`.
Original full logical DB SHA-256:
`37d6ce422319c315e0774e7f6ff9f655b4867bb5e56be0b64f2e4560edab24d3`.
Schema 3 retains 10 records (3 active, 7 superseded), integrity `ok`, no foreign-
key violations. Logical preservation does not imply unchanged WAL/SHM
housekeeping bytes. No administration checkpoint was appended.

Private manifest counts: P4A 42; P4B-PREP 27; configuration repair 21;
qualification 12; predispatch 505; P4C-V2 508; P4D 16; P4E 21; P4F 40;
P4G 28; P4H 46. All matched. Historical verifier preserved P2A registration
`1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33`,
P2B campaign `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055`,
and both results `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`:
each 128 rows independently rescored, five verified files and 256 timing samples.
P2D-O's two stored four-case smokes, all three P2D-W pilots and P2E-0
registration also match. Frozen transport/core/oracle bytes remain unchanged.

The **17-entry** local `completion-manifest.json` has SHA-256
**`178b0fc18d46ad83f0fd991e5b8e8576a842b388eba0de42cef0e037597d40c0`**.
It identifies raw diagnostic hashes; it excludes
itself, subsequent commit receipts and disposable clone/venv/database trees.
It does not authenticate evidence or constitute independent review. Those
raw artifacts remain ignored, so a clone can read this registration/report
and run committed regressions but cannot independently rescore unavailable
private receipts. No publication is implied by a local documentation commit.

## Conditions, limitations and precise next authorization

| Issue                                                                      | Classification / required treatment                                                                                                         |
| -------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| No alpha launch authorization                                              | Launch blocker: separate approval must name operator, disposable/sanitized project and narrow purpose; no model spending implied            |
| Original running process has older shape                                   | Launch blocker **for that process**: do not use it as current P4F–H evidence; authorized owner must stop/restart/verify before any such use |
| Correct source launcher, process ownership and quiescence                  | Mandatory alpha restriction; source commit/argv launch record, seven-tool/scope checks and deliberate EOF/client shutdown                   |
| Trusted local macOS/POSIX, one OS user, ordinary Git roots                 | Mandatory alpha restriction; no shared host, hostile filesystem or unsupported-platform assurance                                           |
| Source/sensitivity review and notebook maintenance                         | Mandatory alpha restriction; active/null/matching assertions never certify truth; manually supersede explicit revisions                     |
| Reset restricted to stopped checkpointed single-project stores             | Mandatory alpha restriction; no recovery bypass, raw sidecar cleanup, original-store reset or automated agent reset                         |
| Retained copies, uncooperative readers and final path races                | Nonblocking only within trusted/disposable scope; no secure erasure or universal concurrency/crash guarantee                                |
| Sparse pages, opaque labels, literal search, byte/work ceilings            | Nonblocking documented limitations; stop/review on failure, do not infer completeness                                                       |
| Partial schema expression, typed generic errors, no runtime revision field | Nonblocking documented limitations with operator guide and reviewed launch record; no unverified process identity                           |
| No selective deletion/export/automatic retention                           | Nonblocking for disposable/sanitized scope; unsuitable if such controls are required                                                        |
| Human burden, authentic usefulness, inference economics                    | Separate future research questions; NOT_MEASURED / INSUFFICIENT EVIDENCE, no automatic campaign                                             |

P4E recommendation 1 is satisfied individually by P4F and here across writes,
search, continuation and inspection. Recommendation 2 is satisfied by P4G and
here in query-independent discovery, exact lineage and bounded read-only
inspection. Recommendation 3 is satisfied by P4H and here across live-server
refusal, controlled retirement, retained copies and explicit new formation.
All three are integrated **within their documented limitations**, not universal
product guarantees. No speculative repair or new feature is recommended merely
to extend this roadmap.

A separately authorized private alpha can reasonably proceed only with those
restrictions. It would assess supervised manual use of existing functionality,
not launch a live A/B comparison, authorize APIs or assert commercial readiness.
If a real implementation defect appears, stop and request bounded review;
this phase did not repair anything.

Reviewed completion paths: this report, [registration](P4I_ASSESSMENT_REGISTRATION.md),
[operator guide](PRIVATE_ALPHA_OPERATOR_GUIDE.md), and minimal [README](../README.md)
status/links. No pre-existing user edits or private artifacts are included.
The actual final local SHA is returned after commit creation, avoiding a
self-referential commit hash. Final expected worktree retains only the user's
P4G formatting edit. **Stop after P4I: no push, release, alpha launch or P5.**
