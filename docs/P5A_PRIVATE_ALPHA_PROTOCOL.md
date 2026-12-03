# P5A — supervised private-alpha protocol and launch preparation

Protocol `p5a-owner-alpha/v1`, registered 2026-12-03 (Australia/Perth).
**Planning complete; launch BLOCKED pending owner selection and explicit P5B
authorization. No pilot has run.** This registration freezes the proposed
procedure, observation definitions and decision rules. It does not pretend
that an unselected task, unapproved environment or unknown outcomes are frozen.
Complete the launch sheet below before execution; substantive changes require
a dated prospective amendment, never retrospective alteration of criteria.

## Purpose, baseline and exclusions

Observe whether one developer can operate the existing lifecycle correctly,
recover important engineering information across genuine sessions, recognize
retrieval misses/obsolete assertions, maintain reviewed records and choose
whether continued use is worthwhile. These are descriptive usability questions,
not a superiority test or a causal efficiency experiment. Ordinary source,
Git, documentation and a contemporaneous notebook remain fully available.

Reviewed P4I completion/starting HEAD:
**`61a34f1d240793f85a1c91435e616d95138a9daa`**, branch
`research/episodic-memory-p2e`. Reviewed production implementation is P4H
**`0b9291f826aec222eed96b402464812df3cfa8d4`**; P4I changed documentation only.
The [P4I gate](P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md) returned CONDITIONAL
GO within operational restrictions, with 438 unchanged tests, 180 adapter
tests and 54 registered integration assertions. Those are **previous P4I
results**, not P5A reruns or pilot observations. P5A hash checks confirm the
same source/tests; no runtime suite or integrated workflow was rerun here.

The initial worktree retains the user's P4G formatting edit, preserved exactly
and excluded from the completion commit. P4E/F/G/H, P4I registration/guide,
relevant [P3B-FINAL authentic workflow](P3B_FINAL_AGENT_ACCEPTANCE.md), and the
[closed P4C feasibility decision](P4C_V2_FEASIBILITY_DECISION.md) inform this
plan. P3B-FINAL establishes one historical functional continuation, not causal
benefit. P4I's ordinary control recovered its synthetic facts without memory.
Neither is an observed P5 pilot task, nor permission to replay a completed fix.

P5A permits documentation and non-destructive readiness inspection only.
No alpha launch, selected-project work, live agent/model session, paid API,
recruitment, source/test change, original-process restart, original config/DB
update, original checkpoint/reset, push or release. P4C remains closed.
No new selector, telemetry subsystem, implementation repair or automatic P5B.

## Eligible environment and owner launch sheet

The proposed first pilot is **manual owner operation**, one developer and one
OS user, supervised on trusted local macOS/POSIX with an ordinary local Git
repository and disposable or explicitly sanitized data. It uses a **separate
project and new project-local store**, never the original research store or a
copy of its memories. No sensitive/irreplaceable data or production services.
The owner may decline this scope; that does not authorize a model-based variant.

The tested environment was Python 3.14.5 / SQLite 3.53.4 with FTS5 / macOS
27.0.1 arm64. Python 3.12+ is a declared target, not a tested matrix. The
source-tree launcher needs the documented POSIX leases/path primitives;
Windows/Linux, shared hosts and network filesystems are unqualified.
Use the [operator guide](PRIVATE_ALPHA_OPERATOR_GUIDE.md), including trusted
paths, explicit reviewed writes, literal retrieval, bounded inspection,
manual supersession and stopped/checkpointed reset limits.

All entries below remain **PENDING OWNER**; no actual project is selected:

| Launch field | Required owner-supplied/verified value before P5B execution |
| --- | --- |
| Operator and scope | One operator identifier; approved project and exact absolute root; permission to access only that project; independent engineering purpose |
| Data review | Sanitized/disposable declaration, excluded paths/content, existing backups/transcripts, no real credentials or irreplaceable state |
| Host | Actual OS/version/architecture, local filesystem/mount, effective-UID ownership, directory permissions, absence of symlink/linked-worktree hazards |
| Runtime | Python executable/version, SQLite version and FTS5 probe; local Git; exact reviewed source commit and clean source hashes; explanation/review of any deviation from qualified environment |
| Launcher | Exact interpreter/`scripts/codex_memory.py serve --root PROJECT` argv and cwd; actual owned process identity where observable; no inference from `serverInfo.version` |
| Project/store | Actual Git HEAD and tracked/index/untracked status; hash-derived project ID; fixed `PROJECT/.local/episodic-memory/memory.db`; config review and ignore rules |
| Task acceptance | Current requirements and locators; permitted files; independently testable behavioral completion/failure criteria; trusted test commands and explicit source checks |
| Operations | Authorized setup/configuration, read tools and per-write review rule; checkpoint save/resume approval separately marked; no destructive maintenance permission implied |
| Evidence | Approved local receipt/notebook paths, fields, permitted source references, retention/review date, access/backup responsibility; no exports or uploads by default |
| Resources | Acceptance or prospective amendment of bounds below; manual dispatch oversight, timing/count method, shutdown responsibility |
| Launch decision | Dated explicit P5B approval referencing this protocol, selected project, task, operations and budgets; no model/API authorization included |

The original connected MCP still lacks P4F response scope. P5A status/search
confirmed that shape; PID and loaded code revision are not exposed. Do not
use it for this pilot and do not restart/reconfigure it during preparation.
A newly approved separate project must use a fresh verified current-source
process. The project's HEAD in status is not the adapter's loaded revision.

## Task eligibility and up to three archetypes

The owner must supply a real unresolved engineering need useful without this
pilot. Require authentic current requirements, one or more durable decisions,
naturally separate sessions, authoritative source access, trusted executable
acceptance tests plus relevant constraint checks, bounded files/dependencies,
and no production/network/secret requirement. Do not split trivial work merely
to generate memory events or invent a defect. No task coding or new oracle is
implemented in P5A. Before starting, freeze the chosen task's actual initial
revision, requirements, expected behavior and test commands in the launch sheet.

| Archetype (not an identified defect) | Genuine need required / possible behavioral oracle |
| --- | --- |
| Small local CLI compatibility maintenance | Owner has an actual parsing/output compatibility requirement; trusted tests cover accepted/rejected inputs, exact exit/output behavior and preservation of unrelated options |
| Local data-format or file-processing maintenance | Owner has a real supported-format/Unicode/boundary requirement; known nonsecret fixtures and failure tests check exact output and no modification on rejected input |
| Bounded library regression and follow-through | Owner identifies an unresolved, reproducible library behavior with earlier constraints; reproduction fails initially, repair passes trusted targeted and relevant regression tests, source review checks constraints not covered by tests |

These are selection aids, not three synthetic tasks or evidence that suitable
defects exist. Reject work that replays repaired P4B/P4D issues, requires changing
the memory runtime, lacks meaningful inter-session continuity or cannot be
verified independently of an LLM judge. If no authentic task is supplied,
remain BLOCKED; do not manufacture one. A single-developer task is not an
independent task-family sample and cannot establish generalization.

## Proposed four-session structure

Four genuine work sessions are the initial bound, contingent on the real task.
If the task completes sooner, end it; do not invent unfinished work to fill
sessions. If more work is needed, stop at the bound and request a prospective
extension instead of hiding extra sessions. Every session has its own objective
and owner-approved completion/failure criteria before execution.

| Session | Independent engineering objective | Memory permitted only when useful and approved |
| --- | --- | --- |
| 1 — understand/reproduce | Confirm actual requirements, inspect source/history, reproduce the need, establish trusted acceptance commands and a short contemporaneous notebook | Status/discovery; review and save a few durable requirements/decisions if helpful; optional separately authorized checkpoint of unresolved work |
| 2 — implement a bounded change | Fresh process; inspect current source and pending work; make the authorized change and run focused acceptance checks | Retrieve/inspect relevant prior assertions, record failures, optionally resume authorized checkpoint; reconcile stale state before relying on it |
| 3 — verify and address genuine findings | Fresh process; run broader relevant regression and source review; address only real in-scope findings | Recover constraints if needed, review/supersede explicit revisions, distinguish dated observations from current guidance |
| 4 — close and decide | Fresh process if needed; confirm task outcome, document residual issues, review maintenance burden and decide continued use | Inspect useful history, update only genuinely changed assertions; no forced final write/checkpoint/reset |

Before **each** session record: objective, actual Git HEAD/status, authoritative
requirements/locators, existing decisions, pending work, approved operations,
resource balance and observable completion criteria. Use the
[session template](P5A_SESSION_OBSERVATION_TEMPLATE.md). Requirements revised
mid-task need original source/order, explicit supersession and a dated amendment
to task acceptance; preserve the prior criteria and observed outcomes.

At continuation, the owner verifies the fresh process/launcher and current
source first, then attempts retrieval/resume where relevant. A source review
before retrieval is allowed and must be recorded; it means subsequent recall
cannot be attributed solely to memory. On stale resume, record the typed error,
review Git/source and pending work, and reconcile explicitly. A new generation
requires separate checkpoint approval, actual expected generation and eligible
active IDs. No forced restoration or compatibility bypass.

At session end record actual outcome, test command/results, useful/unsuccessful
calls, reviewed sources, unresolved work and any maintenance. Review every
proposed write's wording, negation/numbers, source and sensitivity. Update the
notebook contemporaneously; save a checkpoint only if useful and explicitly
authorized for that session. Zero memory calls is an admissible observation,
not missing compliance. Do not force four sessions or calls for data volume.

## Prospective evidence schema and denominators

Use plain Markdown `p5a-observation/v1` records, not telemetry or automatic
interception. Required groups: session header, pre-session plan, operation rows,
requirement/continuity rows, duration intervals, end outcome, owner judgement
and separately labelled later annotations. The template contains no example
observations that could be mistaken for real pilot evidence.

Use opaque pilot/task/session IDs and monotonic local row numbers. Record actual
timestamps with timezone when observed, otherwise `NOT_MEASURED`; never infer
original times from Git/file mtime. Relative source locators should identify
approved evidence, not personal paths. Tool rows record name, outcome/type,
reviewed record IDs, counts and optional measured bytes/time; no raw text by
default. A source being available is different from having consulted it.

Counts are nonnegative integers **only when observed**. `0` is an observed zero,
`NOT_MEASURED` is missing evidence, `NOT_APPLICABLE` needs a reason and `PENDING`
means not yet observed. Do not fill unobserved counters with zeros. Report
measurement coverage and gaps. Present raw n/d alongside fractions; zero
denominator means undefined, never 0% or 100%. No composite score or post-hoc
winner selection. Session outcomes and safety incidents are not averages.

| Measure | Definition, unit and denominator |
| --- | --- |
| Setup/launch usability | Per actual setup attempt: complete/not complete, config issue, launcher argv verification, seven-tool discovery and scope presence. Completed setups / attempted setups; fresh verified launches / attempted launches. Do not count planned attempts |
| Errors and assistance | Typed errors / attempted operations of that type, including failures. Record manual assistance and unplanned recovery as distinct interventions with reason and outcome; merge steps only when same uninterrupted intervention. Report sessions needing assistance / observed sessions |
| Search and emptiness | Every dispatch counts, including retries. Successful searches with zero active records / successful searches; errors reported separately / all attempted searches. Explicit-history-only results do not make active search nonempty |
| Returned relevance | For each `(call ID, record ID)` occurrence, owner labels relevant, off-target or unresolved against that call's recorded information need and source. Relevant/(relevant + off-target) among assessed occurrences, plus assessed/all returned coverage and unresolved count. Repeated appearances count again; report unique IDs separately. Relevance is an annotation, not truth certification |
| Inspection/inventory | Attempted exact-ID calls, attempted inventory pages, successful pages, rows returned, empty pages with continuation and exhausted scans. Count every continuation as a call; scanned rows differ from returned rows. No total-store completeness claim across changing pages |
| Formation/update | Successful newly persisted records, exact same-ID replays, rejected attempts and supersession writes separately; source/sensitivity review attestation per attempted write. Count notebook updates and checkpoint writes separately, never treat replay as new formation |
| Checkpoints | Saves/resumes attempted, succeeded, refused by typed cause; exact pending/caller-state recovery only when compared with an approved known saved state. Successful verified resumes / attempted resumes, with stale refusals separate and not automatically a product defect |
| Durable requirements | Freeze the applicable known requirement set from authorized sources/notebook before continuation. For each: recovered correctly, missed, contradicted/obsolete, or unresolved; record first consulted source and whether memory preceded action. Correctly recovered / applicable assessed requirements and assessed/known coverage. If set completeness is unverified, call this known-set coverage, not global recall |
| Pending work | Use the pre-existing session-end pending list, remove only explicit justified revisions; recovered correct items / applicable assessed items plus assessed/known coverage. Do not retrospectively add only items memory retrieved |
| Reliance and stale assertions | Per consequential decision (one independently actionable code/requirement choice): source-verified before action, not verified, or unknown. Verified / observed consequential decisions, with unknown count. Record old assertion exposure separately from actual reliance; dated historical wording is not automatically false |
| Task correctness | Predeclared behavioral tests and explicit source constraints; record exact commands, pass/fail/error/skip counts and unmet criteria. Owner source review has disclosed judgement limits. Final outcome complete/partial/failed/unknown, never an LLM-only success score |
| Human burden | Stopwatch intervals in seconds for review, notebook, memory administration, ordinary source search and interventions; primary activity categories are mutually exclusive for summation, secondary tags may overlap. Pauses/exclusions explicit; unmeasured intervals stay missing. Report coverage, totals and session durations, not inferred token cost |
| Local/runtime timing | Per operation start-to-response elapsed milliseconds when directly measured; includes launch/transport if applicable. DB-only time NOT_MEASURED unless independently exposed. Human reading time is not included in tool latency |
| Bytes and model economics | Actual UTF-8 response bytes only with approved direct measurement and stated tool-data versus wire scope. No byte-to-token savings conversion. Model tokens/latency/currency NOT_MEASURED under this no-model plan; any later authorized telemetry must cite provider, exact counter/rate basis, cache treatment and gaps |
| Owner judgement | End-session and final free-text assessment: useful records and why; ordinary-source recoverability; friction; incorrect decisions/retries; willingness to continue and discontinuation reasons. Attribute to this owner, do not infer other developers' preferences |

Original observations remain immutable as records of what was seen. Corrections
are dated annotations referring to prior rows, with reason and reviewer; do not
rewrite a failed outcome or silently relabel relevance. This is a manual record
convention, not a new append-only storage/security guarantee. Hash only approved
sanitized receipts at close if authorized; never preserve secret hashes as a
substitute for deleting sensitive content.

## Ordinary workflow and value interpretation

Allow full normal repository search, source/tests/docs, Git history, existing
requirements and the maintained notebook. No artificial withholding, forced
forgetting, prefilled perfect memory priorities or hindsight notebook. Both
notebook and memory formation/update effort count; record exactly what was
written when and why. The developer may use the ordinary workflow exclusively.

For each useful retrieval, record whether the needed fact was already known,
readily recoverable from normal sources, hard to find, unavailable from approved
sources, obsolete or necessity unproven. Cite actual access separately from
speculation about how a hypothetical agent would search. Record source checking
even after successful retrieval and any additional friction. Convenience is
an owner observation, not demonstrated cost savings or unique information.
Do not run a no-memory comparison arm, suppress alternatives, reopen P4C or
claim causal benefit. No generalization from one developer/task.

## Proposed resource and privacy boundaries

These are conservative **operating bounds for supervision**, not statistically
justified effectiveness thresholds. Owner approval or a prospective amendment
is required before dispatch; exceeding them pauses the pilot, not retroactively
changes the denominator. No new enforcement subsystem is built.

| Proposed bound | Rationale and enforcement limitation |
| --- | --- |
| Four sessions, at most 60 elapsed minutes each; setup/close review at most 60 additional minutes | At most 300 minutes of active pilot blocks limits owner commitment; gaps between sessions excluded and recorded. Owner timer/manual stop, not a process/remote-spend guarantee. A running safety-critical operation is stopped safely, with any overrun reported, not hidden |
| Close or pause within 14 calendar days of authorized start | Prevent indefinite scope/collection; scheduling limit, not a claim about long-horizon representativeness |
| At most 30 MCP calls per session / 120 total, including failed calls and setup verification tool calls | Bounded manual attention; owner checks tally before each dispatch. Setup/close verification calls consume the same total. These are maximums, never targets or autonomous-client hard caps |
| At most 20 successful new record/supersession writes total; 2048 UTF-8 bytes of text per proposed write | Small manually reviewable corpus below runtime limits; no requirement to fill it. Same-ID retries still count as calls, not new records. Do not truncate a required assertion to fit: stop/review scope |
| At most one checkpoint save per session, if separately authorized | Keeps observable continuation simple; stale-state reconciliation does not authorize an extra save automatically. Saves and resumes consume call budget |
| No model/agent launches, API calls, remote services or automatic retries | Recommended first scope is human/manual offline use. No subscription-as-zero-cost assumption; no token/currency cap is claimed enforceable by a local timer |
| Minimal manual receipts, no raw session capture; proposed review/disposition within 30 days of pilot closure | Minimize retained content and define owner responsibility. Actual retention date/copies must be approved; this is not an automatic TTL or deletion guarantee |

No model/API budget exists in this plan. A later model-based proposal needs
separate provider/project-exposure approval, currency cap, call/token/retry/time
limits, price basis and demonstrated pre-dispatch admission/stop controls.
Unavailable measurement/enforcement blocks that mode; P4C showed why a timer
or subscription cannot substitute. An explicit no-model manual P5B can proceed
without solving those research controls, if otherwise approved.

Keep sanitized pilot receipts in an approved ignored **separate evidence
directory**, not in memory payloads or Git commits. Maintain the engineering
notebook as ordinary project documentation, with owner review before any commit.
Use IDs/counts/outcomes and relative source locators by default. Raw prompts,
personal chats, hidden reasoning, full source files and tool-output bodies are
not collected. No scraping, automatic session interception or upload. Explicit
additional permission is required for any selected sanitized export, raw-output
sample, model telemetry, additional repository access or external sharing;
permission must name fields, source, purpose and retention, not grant blanket
access. No new private session data was collected in P5A.

The owner must understand backup/export/client-transcript/OS-snapshot copies;
ignored files are not encrypted or erased. Supersession retains old content.
Reset is neither selective deletion nor secure erasure and is **not included
in default P5B permissions**. Any retirement demonstration needs separate
target-specific owner approval, stopped-user review and a fresh preview token.
No original store is ever a pilot reset target. If retention cannot be honored
across known copies, disclose that limitation before collecting information.

## Stop rules and failure classification

Immediately suspend further pilot operations on: destructive safety failure;
unexpected cross-project data; unintended sensitive retention; any original
research-project effect; checkpoint-protection bypass/violation; consequential
reliance on obsolete assertions without proper review; reproducible defect with
unacceptable risk; resource/authorization overrun; or owner consent withdrawal.
Stop the affected work safely, minimize further exposure, preserve only approved
sanitized evidence and seek owner review. Do not persist a raw secret as an
incident receipt, autonomously reset, retry around a refusal or implement a repair.
Consent withdrawal stops collection as well as use; disposition needs owner
direction and honest copy/erasure limitations.

| Classification | Evidence rule |
| --- | --- |
| Implementation defect | Reproducible discrepancy from the supported documented contract; scope and reproduction required, no automatic repair |
| Operator error | Observed deviation from an adequate clear instruction; do not assign blame without evidence or conceal contributing design problems |
| Documentation problem | Missing, ambiguous or incorrect directions contributed; identify exact wording/source and effect |
| Known limitation | Supported documented boundary behaved as specified, such as stale refusal or literal miss; can still make pilot use unsuitable |
| Experimental observation | In-scope unexpected usefulness/friction without established defect or safety breach |
| Unresolved cause | Evidence cannot distinguish causes; retain uncertainty, do not force a classification |

Several contributors may apply; record primary provisional classification plus
alternatives, severity, scope, evidence and review status. Safety consequences
govern stopping independently of classification. A safe refusal alone is not
a safety failure; bypassing it is. Restart after an incident needs explicit
owner review and fresh authorization, not merely a passing test.

## Prospective final decision rules

Safety requirements are mandatory binary gates; usability is exploratory with
no invented numerical success threshold. Use actual task outcome, observation
coverage, source fidelity, burden and the owner's judgement, including negative
evidence. No weighted score or post-hoc definition of a winning task.

| Decision | Prospective rule |
| --- | --- |
| CONTINUE | No unresolved safety/authorization breach; genuine continuation observations and task correctness evidence are interpretable; owner identifies concrete useful convenience and accepts observed maintenance burden. Authorizes only a recommendation for further supervised investigation, not automatic additional sessions |
| REVISE | Specific evidenced usability/documentation/reliability problems merit a bounded proposed follow-up; pause use where safety is uncertain. Name the issue, acceptance criteria and separate authorization needed; do not repair under the pilot |
| STOP | Owner withdraws, safety risk is unacceptable/unresolved, or owner finds maintenance burden/practical usefulness insufficient to justify continued use. Retain negative result; do not invent another task to rescue it |
| INSUFFICIENT EVIDENCE | No genuine continuation opportunity, incomplete provenance/measurement, early unrelated interruption or missing correctness evidence prevents a credible usability judgement. This cannot override a safety STOP |

Decision precedence: mandatory safety/consent stop first; otherwise evidenced
owner discontinuation -> STOP, specific actionable deficiencies -> REVISE,
inadequate observations -> INSUFFICIENT EVIDENCE, and only then the positive
CONTINUE rule. Record mixed findings and why alternatives were rejected.
No cross-task statistical inference, commercial viability, agent-success gain,
memory necessity or causal productivity/economic claim follows a positive result.

## Runtime launch checklist and remaining decisions

All boxes are deliberately unchecked. Check only on actual owner-reviewed
evidence during separately authorized launch preparation; never infer approval
from silence or from this document's existence.

- [ ] Owner selects the actual disposable/sanitized project and authentic task.
- [ ] Exact environment, root, initial Git state, trusted oracle/constraints and permitted edits are approved in the launch sheet.
- [ ] Reviewed implementation commit/source identity and interpreter are verified.
- [ ] Exact source-tree launcher argv/cwd is reviewed; direct module/legacy alternatives are excluded.
- [ ] Fresh selected-project process exposes exactly seven tools and no reset tool.
- [ ] Successful responses contain P4F `verification_scope`; project HEAD is not misread as runtime identity.
- [ ] Correct new project-local store/namespace/config and ignore rules are verified, with no original data copy.
- [ ] Source and sensitivity review procedures are accepted before consequential reliance/writes.
- [ ] Owner confirms no unauthorized old/alternative processes use the selected store; no original-process restart is implied.
- [ ] EOF/client shutdown, quiescence, backups and maintenance responsibilities are assigned; reset remains separately gated.
- [ ] Evidence fields/storage/retention, manual timing/counting, resource bounds and no-model condition are explicitly approved.
- [ ] Checkpoint permission is separately specified per session, or explicitly withheld.
- [ ] Owner explicitly authorizes **P5B launch**, referencing the completed sheet and protocol version.

Selection, data review, actual environment approval, task-specific acceptance,
evidence/retention permissions, budget acceptance, checkpoint choice and P5B
authorization remain outstanding. They cannot be filled on the owner's behalf.
Technical P4I readiness and this planning completion do not clear these gates.

## P5A verification and completion record

Only README status, this protocol and the minimal reusable session template
are completion deliverables. The existing P2E-2 trace format supports explicitly
approved export/import but is not a minimal per-session usability worksheet;
it lacks this pilot's prospective relevance denominators, manual burden and
owner-decision fields. The Markdown template fills that narrow gap without
changing trace tooling or creating telemetry.

Newly performed: branch/HEAD/status and P4I committed-file checks; 172 tracked
file inventory; original DB logical hash/integrity/foreign keys and config hash;
unchanged source/tests and exact user-diff checks; historical registration and
stored-result rescoring; prior private manifest checks; document links/fences,
scope and Git whitespace review. Required task-start status/search used the
existing MCP read interfaces; no original memory was written. No checkpoint
was appended because this phase prohibits original DB modification.

Previously verified, **not rerun**: P4I baseline 438 tests / 26.012 s, final 438 /
25.437 s, 180 adapter tests / 11.095 s and 54 integrated assertions. Original
438-test logs/hashes and all 37 tracked test files were reverified. Passing
historical tests does not establish a new pilot outcome or current live-client
deployment. P5A is documentation-only, so new runtime tests are unnecessary.

Original config SHA-256 remains
`484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`;
original logical DB SHA-256 remains
`37d6ce422319c315e0774e7f6ff9f655b4867bb5e56be0b64f2e4560edab24d3`.
Integrity is `ok`, foreign-key violations zero; original records remain three
active/seven superseded. P4G user-file SHA-256 remains
`deecc85e1360504df9c14444e1a42dbc3e7fbf4a87c9d99f814bc112965e6830`.
Logical preservation does not promise unchanged SQLite sidecar housekeeping.

The initial final-check attempt correctly stopped on an unexpected concurrent
edit to `docs/P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md`. Inspection found
table padding/separator changes plus a leading backslash and blank line;
the remaining normalized content matches the committed report. This edit
was not made by P5A. Its bytes/diff were captured and preserved, SHA-256
`159f0ad34cd824682ce3ecdd3920a4a57a5cc3308d7003d9857056fd31b78e6f`,
and it is excluded from the commit. The failed check and intermediate receipt
manifest remain local. A separate final verifier accounts for this observed
user change explicitly; no source/test or historical-artifact exception was
introduced to conceal a failure.

Exact new commands/checks and receipts are recorded under ignored
`.local/p5a-20261203/`:

```sh
git status --short
git branch --show-current
git log -2 --format='%H %s'
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p5a-20261203/history.log
python3 .local/p5a-20261203/verify.py > .local/p5a-20261203/verification.json
python3 .local/p5a-20261203/verify_final.py > .local/p5a-20261203/verification-reviewed.json
git diff --check
```

Historical output matches P4I, including independent rescoring of both P2B
128-row results, without rerunning campaigns. Twelve historical private
completion manifests cover **1283 entries**, including P4I's 17; all match.
All **78 local documentation links** resolve, Markdown fences are balanced,
and `git diff --check` passes. The narrow credential-literal scan found no
matches; it is not comprehensive privacy verification.
Hashes identify bytes, not independent review or research authenticity. Raw
receipts remain local/ignored and unavailable from a clone alone.

One reviewed local documentation commit is permitted if these checks pass;
its exact SHA is returned after creation, not embedded in its own content.
The final worktree retains the existing P4G edit and the separately observed
concurrent P4I report edit, both excluded from the P5A commit. **Stop after P5A;
request separate explicit P5B authorization and owner selection. No push.**
