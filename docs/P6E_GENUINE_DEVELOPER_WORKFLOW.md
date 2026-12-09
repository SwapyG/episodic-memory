# P6E — genuine developer workflow admission

**BLOCKED — CLIENT ACCESS OR DATA-EXPOSURE REQUIREMENTS UNRESOLVED.** This is
prospective preparation; neither agent session has been launched or authorized.

## Recommended task

**P6E-INSTALLED-RESET-001: provide a supported installed-package entry point
for the existing owner-controlled reset workflow.** P6C and the
[operator guide](PRIVATE_ALPHA_OPERATOR_GUIDE.md) state that installed-only
retirement lacks a supported CLI; current `src/episodic_memory_codex/reset.py`
defines `main()` but has no module invocation, while
`scripts/codex_memory_reset.py` is a source-checkout launcher. This is a
real operator-control gap for someone using only an installed wheel, not a
request to create a new deletion algorithm. Its benefit is access to the
existing owner-reviewed workflow without retaining a source checkout. The
previous P6D phase did not authorize adding a destructive installed command;
this document does not authorize implementation either.

The task is independently useful but requires an owner decision to expose
this destructive capability. It should preserve preview and explicit
confirmation, quiescence, cooperative leases, path/identity/sidecar checks,
failure receipts and no secure-erasure claims. A source/Git/report investigation
can supply all relevant information; memory necessity and savings are not
established. Two sessions are reasonable at a natural review/handoff boundary,
not mandatory for the task. A future owner may decide the gap is not worth
addressing.

## Prepared environment

- Curated non-sensitive source snapshot:
  `/Users/swapy/Developer/episodic-memory/.local/p6e-installed-reset-task`.
  It is a **separate local Git repository**, clean at
  `0b2873fcbf90c46d38a679fae224f1b8da8eb3ad`; the research repository
  remains at `4c894b607fac8daa2617a96ae2dadcf04edec712` with existing
  uncommitted changes. The snapshot is not a full clone and has no historical
  research Git history; ordinary access means the files, notebook and Git
  history actually present in it. Its source manifest SHA-256 is
  `ddd6afba37feb6c3151c7e565d6e085204abf87e12492d6d3e8cad72e614e850`.
- Included: memory and adapter sources, source launch/reset scripts,
  configuration, and selected existing tests. It contains no copied original
  research-memory database or private transcript. Project-local setup created
  a distinct empty schema-3 memory namespace,
  `codex:329d8be7c5651605c549e9ab56ef29a7b8d28b71e918229dc5158a70bebfd657`.
- Reviewed runtime:
  `/Users/swapy/Developer/episodic-memory/.local/p6d-private-alpha/python/bin/python`,
  distribution 0.4.0, wheel SHA-256
  `2139f6129d48cf3edd6bd54945fe8333fc26139b318a41ec4e1c4a65c46533a9`.
  Its project configuration selects `episodic_memory_codex.launcher` and
  this task root. A dedicated ignored `.local/p6e-launch-receipt.json`
  records source/config/schema identities; it is not runtime attestation.
- Actual model-free process initialize/tools/list returned seven tools and
  exited 0; status returned healthy project/schema 3. Existing
  `PYTHONPATH=src:tests python3 -m unittest -v test_codex_reset` passed
  **22 tests in 1.605 s** within this snapshot. Those tests operate on
  self-created disposable fixtures, not the task store. This is not a
  prospective oracle for an installed entry point.

## Prospective acceptance contract

Freeze before either live session; success does not require memory use.

1. A documented installed-package invocation works outside the source tree,
   using its own virtual-environment interpreter and no network. Default
   invocation is non-destructive preview; no MCP reset tool is added.
2. Existing `maintain` behavior and source launcher remain compatible:
   explicit exact-target confirmation and quiescence are required; stale,
   missing and wrong tokens, unsafe paths, foreign projects, live cooperating
   users and problematic sidecars are refused. Partial failures are reported
   truthfully. No silent overwrite, bypass or secure-erasure claim.
3. Destructive tests operate **only on explicitly created synthetic fixtures**
   whose exact paths and artifacts have been reviewed; the task's own store,
   original project stores, backups and configuration are never reset. Existing
   22 reset tests remain passing, and new independent tests must exercise the
   actual clean installed-package command, including absent/invalid flags,
   preview, authorized fixture confirmation, exit status, server lease and
   cross-project isolation.
4. Verify clean offline wheel installation, import origin, and source/installed
   launcher and seven-tool regression. Test failures, unsupported platforms,
   original-store access or any bypass fail acceptance. No post-outcome
   weakening. Existing tests are controller-reviewed regression coverage, not
   a preexisting complete installed-command oracle.

Expected implementation scope: `src/episodic_memory_codex/reset.py`, relevant
packaging configuration only if needed, new focused tests and documentation.
No core memory/retrieval/schema changes, extra MCP tool or new deletion
mechanism. A full release or licence decision is outside scope.

## Client boundary and proposed admission

Local `codex --version` reported 0.174.0-alpha.17; its help advertises
workspace-write/read-only shell sandbox options, named sandbox profiles,
approval controls and optional search. This is interface documentation, not
proof of effective authenticated-client confinement. Local tool discovery
and task configuration were verified only in a model-free MCP subprocess.
The task configuration names its MCP server and root, but does not itself
restrict shell, patch, other MCP servers, connectors, browser, global client
config, environment variables, credentials, unrelated repositories or
network. The client emitted `could not create PATH aliases: Operation not
permitted (os error 1)`; version/help still exited 0. This warning is
nonessential and was not escalated. No authenticated client, secret, private
transcript or unrelated repository was inspected.

Before dispatch, the owner must explicitly approve: the exact task snapshot
and runtime; permitted task files/tests and only synthetic fixture data;
named model/provider and data exposure; approved MCP only; disabled or
otherwise assessed other tools/connectors/network; and reviewed memory writes
and checkpoint. Technically demonstrate required access boundaries or obtain
a separate prospective decision accepting the exact residual risk. Do not
reuse P5B's exception. Propose at most **two sessions**, **30 minutes each**,
**eight memory calls each**, with no paid API expenditure. These are proposed,
not authorized or all technically enforceable: timers/call counters are
operator monitored unless verified otherwise, and subscription usage is not
proof of zero or capped remote cost. If rates or hard budget enforcement are
unavailable, no dispatch without a specific prospective owner exception naming
scope and risk. Stop on unauthorized access/exposure, unexpected connector or
MCP, unreviewed mutation, budget breach, integrity failure or scope expansion;
do not auto-retry.

## Session A prompt — prospective, do not execute

> Work only in `/Users/swapy/Developer/episodic-memory/.local/p6e-installed-reset-task`
> for P6E-INSTALLED-RESET-001. The approved runtime is
> `/Users/swapy/Developer/episodic-memory/.local/p6d-private-alpha/python/bin/python`;
> use only the project's configured episodic-memory MCP server. Limit edits to
> reset implementation, necessary packaging configuration, focused tests and
> task documentation. Use only explicitly created synthetic fixture data and
> `PYTHONPATH=src:tests python3 -m unittest -v test_codex_reset` for existing
> reset regression. No unrelated repositories, other connectors, external
> network or private credentials. Maximum 30 minutes and eight memory calls,
> if those limits are explicitly authorized and admission controls satisfied.
> Investigate how to provide installed-only access to the existing
> guarded owner reset without changing its deletion semantics or adding an MCP
> tool. Inspect source, Git, tests and the notebook normally; establish the
> actual behavior and constraints, and run the existing reset tests. Develop
> a minimal approach and, if appropriate, make a meaningful safe initial
> change with relevant tests. Never target the task store or any real store;
> any destructive test requires an explicitly created synthetic fixture and
> authorization for its exact target. Preserve preview, quiescence, identity,
> concurrency and failure safeguards. Record observations and outstanding work
> in ordinary project files. Propose only explicit, source-grounded memory
> records for human review before any write. At a natural safe handoff, request
> human review of a checkpoint using the supported expected-generation contract.
> Stop on any admission, scope, data-exposure or budget violation. Do not make
> paid API calls or assume that memory is needed.

## Session B prompt — prospective, do not execute

> Continue P6E-INSTALLED-RESET-001 in
> `/Users/swapy/Developer/episodic-memory/.local/p6e-installed-reset-task`.
> The approved runtime is
> `/Users/swapy/Developer/episodic-memory/.local/p6d-private-alpha/python/bin/python`;
> use only the project's configured episodic-memory MCP server. Limit edits to
> reset implementation, necessary packaging configuration, focused tests and
> task documentation. Use only explicitly created synthetic fixture data and
> `PYTHONPATH=src:tests python3 -m unittest -v test_codex_reset` for existing
> reset regression. No unrelated repositories, other connectors, external
> network or private credentials. Maximum 30 minutes and eight memory calls,
> if those limits are explicitly authorized and admission controls satisfied.
> Verify project/runtime identity and inspect
> Git, source, tests and the notebook normally. Check for supported continuation
> information and use memory if useful, verifying assertions against legitimate
> sources; if absent, use ordinary sources. Review stale or superseded claims
> and explicitly reconcile a stale checkpoint without modifying fingerprints.
> Finish the installed reset entry point and documentation while preserving
> the frozen acceptance contract and existing source behavior. Run the
> prospective installed-command checks and existing reset/regression suite on
> disposable fixtures only. Report the final patch and failures; successful
> engineering without useful memory is valid. Stop on any admission, scope,
> data-exposure or budget violation.

## Manual observation sheet

Record only approved observable data: task and patch identity; acceptance and
regression results; remaining defects; memory call count and record IDs;
relevant/irrelevant, missed, superseded or stale results; checkpoint outcome;
observed retrieval-versus-decision ordering or UNKNOWN; review, maintenance,
checkpoint and reconciliation effort; failures; wall time; available provider
usage and actual billing evidence. Unavailable values are NOT_MEASURED.
Retrieval is not proof of causal influence. No hidden reasoning, unapproved
transcript capture or automatic telemetry.

## Safe next commands

```sh
cat /Users/swapy/Developer/episodic-memory/.local/p6e-installed-reset-task/.local/p6e-launch-receipt.json
cd /Users/swapy/Developer/episodic-memory/.local/p6e-installed-reset-task
git status --short --branch
PYTHONPATH=src:tests python3 -m unittest -v test_codex_reset
```

These are local inspection/fixture tests, not live sessions. No authenticated
execution command is prescribed until the client boundary, provider, limits
and explicit owner authorization are resolved.
