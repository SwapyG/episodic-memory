# P5C-R — research handoff and prospective developer readiness

2026-12-08, Australia/Perth. This is a local planning handoff, not authorization
to implement, launch an agent, modify memory or run an experiment.

## Retrospective conclusion

[P5C-Q](P5C_CORPUS_QUALIFICATION_DECISION.md) identified ten candidate episodes,
two provisional leads in two tentative family clusters and zero independently
qualified families. Both leads are completed, exposed to outcomes and suitable
only for possible retrospective review. The evidence does not establish memory
necessity, causation or cost savings. No independent qualification occurred here.
The [register](P5C_CORPUS_CANDIDATE_REGISTER.md) and
[oracle matrix](P5C_TASK_FAMILY_AND_ORACLE_MATRIX.md) provide detailed evidence;
P5B and P4C remain closed.

## Independent review packet

| | Q1 — P3B-FINAL configuration | Q3 — P5B Click wrapping |
| --- | --- | --- |
| Earlier requirement | Repair an empty existing configuration while retaining unrelated TOML and duplicate-entry protection. | Preserve default wrapping and raw-paragraph behavior while adding opt-in newline preservation. |
| Earlier / later source | Earlier research commit e6152837e5fe8eab125a4a3cd407f66af3acf50b; later repair 4c15b05b7676702e312c3a35ff47b0482d5e6803 and tests/test_codex_config.py. | Earlier Click commit 08b803cf32ceb2ae6a772c62d5da42757a897d44; later uncommitted local patch, SHA-256 e6a4086658528b52798829e5c4663320e8236f6052891793c33f985deae64857, as recorded in [closure](P5B_CLOSURE.md). A patch hash is not a later commit. |
| Chronology / tests | [P3B-FINAL report](P3B_FINAL_AGENT_ACCEPTANCE.md) describes distinct A/B processes, a saved requirement and checkpoint followed by retrieval, repair and tests. Original private session evidence was not inspected. Later configuration tests exercise empty/nonempty and duplicate behavior. | [P5B closure](P5B_CLOSURE.md) records baseline, later implementation and acceptance: historical v1 22/23; corrected v2 23/23; formatting 49 passed. Original default tests exist at the earlier commit. |
| Dependency / wrong outcome | Compatibility is plausibly material: truncating the config could fix the empty case while losing unrelated settings. | A global wrapping change can pass opt-in examples while breaking raw paragraphs or changing defaults. |
| Oracle / contamination | Later tests postdate repair and need independent review. Freeze an independent oracle and assess mutation sensitivity; a replay could expose completed fixes and tests. | The width-60 v2 expectation changed after v1's observed failure. Independent contract and mutation review and prospective registration are needed. Patch, tests and public model training may leak outcomes. |
| Missing evidence | Exact approved original prompts, source chronology and observed access/decision ordering; private evidence requires separate approval. | Complete approved prompt and independent provenance/oracle review. Individual development-session memory results, decision ordering and final message were **not retained**, according to closure; do not assume they can be recovered. |

Questions for an independent reviewer, using only appropriately approved and
sanitized evidence:

1. Does the earlier constraint precede and materially affect the later task?
   Was it explicit in the later prompt or readily recoverable from ordinary sources?
2. What source cutoff preserves legitimate repository, Git, documentation and
   notebook access while excluding later solutions equally for both conditions?
3. Would plausible wrong implementations pass ordinary checks, and would an
   independently controlled oracle detect them without overfitting the patch?
4. Are consent, ordering and provenance corroborated, and is the family
   independent of other cases?
5. Which outcome exposure and missing information cannot be eliminated, and
   what conclusions remain defensible?

Review preparation is not independent review. Treatment-exclusive underlying
facts produce an information-access contrast, not matched-information
retrieval-efficiency evidence.

## Genuine prospective engineering candidates

These are developer needs, not pre-qualified research tasks. No code was changed.

### 1. Bounded retrieval-miss assistance — strongest small candidate

[P4E](P4E_MEMORY_USABILITY_GATE.md) reports natural-language misses and the
snapshot/snapshots contrast. [P4I](P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md)
reports four literal-query misses despite deterministic exact-term search.
Current source in src/episodic_memory/records.py still joins literal alphanumeric
terms with AND. Inventory and exact-ID inspection now exist; P4E's earlier
recommendation to build them was completed in P4G. This is an observed usability
limitation, not a newly reproduced defect in this phase.

**Need and outcome:** provide concise guidance after an empty search for a
user-selected exact term, bounded inventory, exact-ID inspection and ordinary
source verification. A separately authorized task could improve and verify
operator documentation, or consider a narrowly reviewed opt-in diagnostic.
Neither should silently change ranking, query semantics, temporal/project
filtering or imply an empty result proves absence. Do not automatically broaden
queries: P4E's fallback recovered more required records in its small diagnostic
while lowering fixed-label precision and increasing calls and bytes.

**Proposed acceptance:** with a disposable store and existing public interfaces,
verify a documented literal miss, a separately selected exact-term hit, bounded
pagination including an empty page with continuation, exact-ID source/state
inspection, and a genuinely absent fact that remains unresolved. Check project
isolation, superseded-state labels, no writes and current resource bounds.
Guidance must require source review and explain returned assertions are not
verified truth. A code change needs automated negative/boundary tests;
documentation-only work needs link and example checks. Do not claim semantic
search improvement.

**Historical dependencies:** P4E's precision trade-off and P4G/P4I's inventory,
pagination and state contracts. A future task's actual dependency must be
recorded prospectively, not assumed from this proposal.

### 2. Safe data portability — scoped product gap

P4I identifies missing selective deletion, export and automatic retention;
whole-store reset is neither selective deletion nor secure erasure. Portability
is a genuine capability gap, but no concrete owner use case or export contract
has been established. Before implementation, define selection, format,
lineage, redaction review, destination authorization, consistency and failure
behavior. A future export oracle would need bounded project isolation, explicit
selection, no silent overwrite and failure tests. This is larger and more
privacy-sensitive, and does not authorize copying the current store.

### 3. Installation verification — known environment gap

P4I verified a source-checkout workflow, not wheel/package installation; the
[README](../README.md) says the build backend and wheel install were not tested
in that observed environment. If a distributable is needed, separately
authorize isolated offline build/install checks with explicit dependency
availability and no unexpected network. Acceptance would include clean
environment, current-source identity, seven-tool discovery, restart and truthful
failure reporting. Packaging and installation are not authorized here.

## Minimal prospective evidence protocol

Use manually reviewed notes only when a future ordinary task is separately
authorized. No instrumentation or capture is enabled here. Distinguish
OBSERVED events and permitted source references from OWNER/DEVELOPER ASSERTED
notes; mark gaps UNKNOWN. Review fields for privacy and never capture
credentials, hidden reasoning, private transcripts or unapproved source content.

**Before work:** identify the genuine task and objective; record starting Git
revision and working-tree state; cite current requirements, earlier decisions
and supersessions; identify authorized Git/repository/docs/notebook sources;
record expected acceptance criteria and allowed files/tests. Obtain owner
approval for data fields, location, retention and any memory operations.

**During work:** note observable session boundaries, approved sources and tool
observations, explicit requirement revisions, decisions, errors and corrective
actions. Record timestamps only when actually observed, and identify gaps.

**After work:** identify final patch or commit, exact acceptance/regression
commands and results, historical constraints checked and unresolved limitations.
Separate engineering, memory administration and observation costs without
double-counting; unavailable tokens, currency or latency are NOT_MEASURED.
Independent reviewers must assess provenance, counterfactual relevance, family
independence, source parity and oracle sensitivity before any eligibility claim.
Ordinary notes are not an experiment.

## Developer-alpha milestone and gates

Recommend bounded retrieval-miss assistance as the smallest justified next
milestone, subject to new scoped implementation authorization. It makes the
existing literal-search workflow clearer without requiring a powered study.
Source-tree MCP, SQLite, inventory, inspection, checkpoint and reset capabilities
have prior local tests within their documented scope; none was rerun here.

Before an actual alpha, define the project and exposure, use sanitized/disposable
data, review memory writes, and explicitly address process, MCP, connector and
filesystem boundaries. The completed P5B session used an owner-accepted
exception; its [closure](P5B_CLOSURE.md) says authenticated client tool
confinement remained unverified. That exception does not authorize another
session. SQLite is not encryption; reset is not secure erasure; backups and
external copies need separate handling. Provider resource limits, actual
authorization and stopping rules remain necessary where applicable.

Scientific readiness has separate blockers: zero independently qualified
families, unreviewed original evidence and oracles, outcome contamination,
source parity and observational gaps. Passing product tests cannot establish
memory effectiveness, causal savings or generalization.

## Execution and integrity

Starting research HEAD was 4c894b607fac8daa2617a96ae2dadcf04edec712 on
research/episodic-memory-p2e, with pre-existing tracked and untracked owner
changes. A before/after SHA-256 inventory covers Git-visible tracked and
untracked nonignored regular files plus HEAD, status and tracked diff; ignored
stores and unrelated paths are outside its scope. The final comparison found
all 194 originally inventoried files byte-identical, the same HEAD and tracked
diff, and precisely this document as the one new Git-visible file. Existing
status entries remained present. `git diff --check` exited 0; a local check
found no broken relative links or unbalanced code fences in this document.
These checks do not cover ignored file contents or filesystem metadata.
No tests or model sessions
were run; no memory, runtime source, frozen oracle or Click checkout was
modified. No network or paid service was used. Additional direct expenditure:
AUD $0.

One search named nonexistent docs/P4H_PROJECT_MEMORY_RESET.md and reported
“rg: docs/P4H_PROJECT_MEMORY_RESET.md: No such file or directory (os error 2)”.
This was a wrong filename, not a permission denial; the actual
[P4H report](P4H_OWNER_CONTROLLED_PROJECT_RESET.md) was identified from the
README. No permission error or escalation occurred. No independent review is implied.
