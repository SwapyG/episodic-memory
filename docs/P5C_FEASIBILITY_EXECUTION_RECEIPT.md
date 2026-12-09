# P5C-F — sanitized execution receipt

2026-12-08, Australia/Perth. Scope: documentation, bounded non-destructive
local inspection, deterministic calculations and offline tests only. No new
model/agent session, paid API/service, memory tool call, memory write,
checkpoint, reset, remote publication, push, installation, privilege escalation
or external data transfer was performed. Additional authorized and observed
direct monetary expenditure: **AUD $0**; time and subscription value were not
measured. No credentials or raw private memory contents were inspected.

## Before state

`pwd` and `git rev-parse --show-toplevel`: `/Users/swapy/Developer/episodic-memory`.
Branch `research/episodic-memory-p2e`, HEAD
`4c894b607fac8daa2617a96ae2dadcf04edec712`. The before-state Git inventory
contained **185 tracked/untracked nonignored regular files**. Existing tracked
changes: `AGENTS.md`, `README.md`, `docs/P4G_MEMORY_INVENTORY_AND_INSPECTION.md`,
`docs/P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md`. Existing untracked files:
`docs/DEVELOPER_USE_AMENDMENT.md`, `docs/P5B_CLICK_SESSION_RESULT.md`,
`docs/P5B_CLOSURE.md`, `docs/P5B_ORACLE_V2_VERIFICATION.md`,
`docs/P5B_SUPERVISED_EXECUTION.md`, `docs/P5C_EXPERIMENT_DESIGN.md`,
`tests/test_memory_call_guard.py`, `tests/test_memory_pilot_setup.py`,
`tools/memory_call_guard.py`, `tools/memory_pilot_setup.py`. These were not
assumed to be disposable or reset. `git submodule status` returned no entries;
this does not prove absence of every manually nested repository. The authorized
Click checkout is a separate sibling, not a Git submodule.

Click HEAD `08b803cf32ceb2ae6a772c62d5da42757a897d44`, branch
`pilot/p5b-click-3016`, 179 tracked/nonignored regular files; existing changes
`CHANGES.md`, `docs/documentation.md`, `src/click/formatting.py`,
`tests/test_formatting.py`. Initial binary diff SHA-256:
`e6a4086658528b52798829e5c4663320e8236f6052891793c33f985deae64857`.
Frozen v1 SHA-256 `513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883`;
v2 SHA-256 `fa4bef9ebabbc6b946280b49d30fc965c5d7f13acddb2eb8f32163ec68bed74e`.
The inventory used in-memory hashes, not a new private artifact export. It did
not inventory every ignored file or hash database contents in this phase.

## Inspected sources and evidence

- `AGENTS.md`, [P5C design](P5C_EXPERIMENT_DESIGN.md),
  [P5B closure](P5B_CLOSURE.md), v1/v2 acceptance files, v2 verification
  receipts, session status and approved onboarding receipt metadata.
- [P1A report](P1A_REPORT.md), [P2B report](P2B_REPORT.md),
  [P2D-W report](P2D_W_REPORT.md), [P2E-1 episodes](P2E_1_REAL_EPISODES.md),
  [P2E-1 recoverability matrix](P2E_1_RECOVERABILITY_MATRIX.md),
  [P2E-2 report](P2E_2_REPORT.md), [P2E-3 decision](P2E_3_RESEARCH_DECISION.md),
  [P3B-FINAL](P3B_FINAL_AGENT_ACCEPTANCE.md), [P4A](P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md),
  [P4C predispatch](P4C_PREDISPATCH_READINESS.md), [P4C v2](P4C_V2_FEASIBILITY_DECISION.md),
  [P4I](P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md), and P5B qualification,
  supervised execution, session and oracle verification reports. Some older
  evidence is referenced via these reports; it is not presented as newly
  independently observed or independently reviewed.
- Actual `src/episodic_memory/{store,records,context,checkpoints,_database}.py`,
  `src/episodic_memory_codex/{__init__,__main__,inspection,coordination,compatibility}.py`,
  `src/episodic_trace/__init__.py`, `tools/memory_call_guard.py`, relevant
  tests and the authorized P5B supervisor source. `rg` used for function/test
  discovery. No guard, runtime, fixture, configuration or research database
  was edited. The prior user edits are not attributed to this assessment.

## Commands and outcomes

Commands were run without interactive input; long test execution had a
120-second subprocess timeout. Representative exact commands:

```sh
pwd
git rev-parse --show-toplevel
git branch --show-current
git rev-parse HEAD
git status --short --untracked-files=all
git submodule status
git -C /Users/swapy/Developer/memory-pilot/click status --short --untracked-files=all
git -C /Users/swapy/Developer/memory-pilot/click rev-parse HEAD
python3 --version
codex --version
PYTHONPATH=src PYTHONDONTWRITEBYTECODE=1 python3 tests/run_offline.py
git diff --check
git -C /Users/swapy/Developer/memory-pilot/click diff --check
```

The test command ran via a `subprocess.run(..., timeout=120)` wrapper: **exit 0,
453 tests, OK, 29.903 s runner time, 30.043 s wall**. The existing parent
runner installs a Python socket audit hook and exits nonzero if its own audited
socket attempts occur. This is not an OS-level network proof for every spawned
child. The wrapper printed only the output tail; the runner's separate stdout
counter line was not retained in this audit. Tests use disposable fixtures;
no persistent research store was targeted. No prior benchmark campaign was
rerun. Python 3.14.5, SQLite 3.53.4, in-memory FTS5 creation, macOS 27.0.1
arm64, Git 2.49.0, 729,088,000,000 bytes free at observation and Codex
`0.174.0-alpha.17` were observed; free space and versions can change.

The `codex --version` command returned exit 0 and version, but also printed
`WARNING: proceeding, even though we could not create PATH aliases: Operation
not permitted (os error 1)`. Affected capability: optional client PATH alias
creation in the sandbox; the version remained available. This was not essential
to the audit, so no identical retry or escalation was attempted. Exact alias
path was not reported by the client. The separate historical v2 verification
reported a read-only SQLite logical-dump failure; **this assessment did not
retry it** or read research-memory contents. No current user-data permission
error was otherwise observed; this is not proof all resources are accessible.

Statistical calculations used Python standard-library `math.comb` and exact
enumeration of 12 independent paired binary outcomes, with `q=P(discordant)`,
`delta=P(B-only)-P(A-only)`, `p+=(q+delta)/2`, `p-=(q-delta)/2`; sum
`comb(12,m)*comb(m,x)*p+**x*p-**(m-x)*(1-q)**(12-m)` for outcomes with
`min(1,2*sum(comb(m,k), k=0..min(x,m-x))/2**m)<=0.05`. The [assessment](P5C_FEASIBILITY_ASSESSMENT.md)
reports scenario values and assumptions. The binary search for 80% power was
performed on `0 <= delta <= q` with 50 iterations. The Wilson example uses
z=1.959963984540054; the 12/12 exact lower bound is `0.025**(1/12)`. These
are hypothetical calculations, not empirical P5C results or an adequately
powered sample-size determination.

## Authorized deliverables and after state

Only the following new documentation files were intentionally created:

1. [P5C_FEASIBILITY_ASSESSMENT.md](P5C_FEASIBILITY_ASSESSMENT.md)
2. [P5C_INSTRUMENTATION_GAP_MATRIX.md](P5C_INSTRUMENTATION_GAP_MATRIX.md)
3. [P5C_READINESS_CHECKLIST.md](P5C_READINESS_CHECKLIST.md)
4. [P5C_IMPLEMENTATION_ROADMAP.md](P5C_IMPLEMENTATION_ROADMAP.md)
5. This receipt.

Before/after comparison rehashes each previously inventoried regular file and
both oracles; compares research/Click Git HEAD, binary diffs and Click status;
and checks no non-deliverable nonignored file appeared. Existing P4G/P4I user
diffs are preserved byte-for-byte. No intentional application implementation or
Click changes occurred. Temporary test fixtures were created/cleaned by the
existing test suite; no broader absence-of-side-effects guarantee is implied.
Ignored paths were not exhaustively inventoried, and database files were not
opened for content checks; absence of unintended changes outside inspected
boundaries is **NOT VERIFIED**. Frozen P5B results retain their original scope.

Document fences and relative links, inventory assertions and both `git diff
--check` commands were checked after drafting. The sole warning above did not
prevent unrelated work. No escalation, security bypass, secret inspection,
private artifact copying, paid call, external research execution or publication
was attempted. No unintended nonignored change was observed. Independent
external review and authenticated client-wide isolation remain unverified.

**Verdict: NOT READY — REMEDIATION REQUIRED.** Critical blockers: authentic
independent corpus/source consent, mutation-tested independent oracles,
complete privacy-approved observation, actual multi-surface arm isolation,
power and validity plan, priced authorized budget, and prospective
registration. Recommended next bounded stage: owner-authorized authentic
source/episode qualification with independent review; do not begin another
stage automatically.
