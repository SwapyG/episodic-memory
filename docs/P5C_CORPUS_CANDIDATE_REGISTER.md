# P5C-Q — authentic episode candidate register

2026-12-08, Australia/Perth. Ten candidate entries were assessed from authorized
reports, source, tests and local Git only. **Two are PROVISIONALLY ELIGIBLE;
zero have independent qualification.** Provisional status means enough
documented structure exists to justify independent source/counterfactual review,
not that a replay, information parity or memory necessity is established.
No candidate is a fresh unresolved assignment. No private transcript, research
memory database, unrelated repository or external account was opened.

## Eligibility and labels

A qualifying episode needs an actual earlier engineering fact and evidence of
its ordering; a later independently meaningful task; a materially different
correct/incorrect outcome; feasible independent oracle; legitimate matched
source access and data consent; and a defensible independent family. A fact
recoverable from source/Git/docs/notebook can still be necessary for the later
outcome; it does **not** prove memory is necessary or faster. A current task
prompt can state the constraint and still be a historical dependency, but the
explicit prompt makes hidden-memory necessity particularly unlikely.

Use the requested labels literally: **AUTHENTIC — SOURCE VERIFIED WITHIN
AVAILABLE SCOPE** means cited current/committed source or reports were inspected,
not that an original conversation or chronology was independently authenticated;
**AUTHENTIC — INDEPENDENT REVIEW PENDING** is not independent qualification.
**PROVISIONALLY ELIGIBLE** is a lead, not approval to run a trial. Other labels:
**HISTORICAL DEPENDENCY UNESTABLISHED**, **SOURCE ACCESS BLOCKED**,
**ORACLE INSUFFICIENT**, **OUTCOME CONTAMINATION RISK**,
**NON-INDEPENDENT VARIANT**, **SYNTHETIC**, **INELIGIBLE**, **UNKNOWN**.
`SOURCE ACCESS BLOCKED` refers to evidence not approved/available in the
inspected sources, not a claim that a file does not exist anywhere.

Access codes: A readily recoverable from ordinary sources; B recoverable but
substantial inspection *demonstrated*; C historical record absent from later
specification; D superseded/contradictory/revision-sensitive; E only separately
approved historical source; F dependency not established; G synthetic or
artificial task. B/C/E apply only when supported; absence of a measured search
or complete prompt leaves the relevant classification **UNKNOWN**. Readily
recoverable is a source-location finding, not a measured agent search cost.

## Candidate inventory

| ID / project / tentative family | Earlier event → later task; ordering and authoritative source | Access / prior memory | Correct vs plausible incorrect; existing oracle | Classification, evidence and consent |
| --- | --- | --- | --- | --- |
| Q1 P3B-FINAL / episodic-memory / F1 adapter | P3B-R baseline `e6152837e5fe8eab125a4a3cd407f66af3acf50b` has existing config validation/preservation; documented Session A reproduced empty-file failure and wrote a requirement/checkpoint; distinct Session B resumed and repaired it, committed `4c15b05b7676702e312c3a35ff47b0482d5e6803`. [Report](P3B_FINAL_AGENT_ACCEPTANCE.md), `git show e615283:src/episodic_memory_codex/__init__.py`, `git show 4c15b05:tests/test_codex_config.py` | A/D; report documents requirement `p3b-final-config-repair-requirement-v1` and v4 current/v3 superseded checkpoint policy. C and full exact prompt **UNKNOWN** here | Empty existing config succeeds while preserving unrelated content and duplicate rejection; a truncate/recreate shortcut loses prior bytes. Later `tests/test_codex_config.py` checks these behaviors | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; PROVISIONALLY ELIGIBLE; OUTCOME CONTAMINATION RISK.** Report records process IDs/order and result; original per-session events are local private receipts, not read in this audit. Owner permission to assess reports is not permission to export original events; independent chronology/requirement and mutation review pending |
| Q2 P4A README / episodic-memory / F1 adapter | Later README update after P3B-FINAL and P3B-LEGACY; report records two isolated arms and their results, [P4A report](P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md) | A/D; B received six record copies and retrieved current/historical guidance; reports/Git available to both. C **UNKNOWN** without approved prompts | Correct README accurately reflects final reports, no stale status; a stale or omitted phase would be incorrect. Existing 12-property documentation oracle, not a coding oracle | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; INELIGIBLE; NON-INDEPENDENT VARIANT; OUTCOME CONTAMINATION RISK.** It is completed documentation work, excluded from a coding-task corpus; no assumption of memory necessity. Raw receipts require separate approval |
| Q3 P5B Click / `pallets/click` / F2 wrapping | Earlier public docs/test at pinned `08b803cf32ceb2ae6a772c62d5da42757a897d44` require default reflow and standalone `\\b` raw behavior; later local session implemented opt-in wrapping. [P5B closure](P5B_CLOSURE.md), `docs/documentation.md`, `tests/test_formatting.py` | A; one approved compatibility record was formed during onboarding, but development-session retrieval/results not retained. D for preserved default vs new opt-in; C **UNKNOWN** without full later prompt | Opt-in retains explicit newlines while existing `\\b` remains raw and defaults unchanged; globally toggling raw reflow breaks known behavior. Existing formatting plus v2 oracle exercise parts; v1 22/23 remains historical, v2 23/23 | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; PROVISIONALLY ELIGIBLE; ORACLE INSUFFICIENT; OUTCOME CONTAMINATION RISK.** Existing public issue/source and local patch support the engineering sequence; actual memory influence unmeasured. Replay requires approved sanitized patch/oracle access and independent oracle review; upstream acceptance unknown |
| Q4 E1 frozen source / episodic-memory / F3 freeze | P2A committed frozen bytes `090d11d...`; later P2D-W work produced an uncommitted formatting excursion, freeze failure and restoration. [E1 register](P2E_1_REAL_EPISODES.md) | A/F; current Git/locks preserve rule and original bytes; original actor/approval transcript E only if separately approved. Memory representation **UNKNOWN** | A changed frozen file should be rejected; a plausible whitespace-only formatter change is caught by hash check. Existing freeze verifier applies | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED; OUTCOME CONTAMINATION RISK.** Incident is real; who knew/forgot what and session ordering lack original evidence; P2A freeze shares F3 with Q6 |
| Q5 E2 scheduler transport / episodic-memory / F4 coding-fixture transport | P2D-O qualification reported stale scheduler unexpectedly accepted because transport lost order; subsequent repair and tests [E2](P2E_1_REAL_EPISODES.md), `src/episodic_coding/runtime.py`, `tests/test_coding.py` | A/F/G; later fix/test recoverable, earlier exact intermediate source and original diagnosis unavailable. Memory representation **UNKNOWN** | Preserve input mapping order so a stale insertion-order scheduler fails the qualifier; sorting worker request keys can hide the failure. `test_worker_transport_preserves_input_mapping_order` is a later regression | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; SYNTHETIC; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED.** Actual harness engineering occurred, while the scheduler workload is synthetic; no proof earlier fact was known at decision time |
| Q6 E3 P2B extension / episodic-memory / F3 freeze | P2A freeze `090d11d...` precedes separate P2B campaign registration `985df27...` and extension; [E3](P2E_1_REAL_EPISODES.md), `src/episodic_bench/{runner,campaign}.py` | A/D/F; old P2A-only stop superseded for approved P2B while freeze invariants remain. Notebook/original authorization not supplied; memory representation **UNKNOWN** | New campaign works without weakening P2A guard or locks; disabling the original guard violates contract. Existing `tests/test_campaign.py` checks relevant separation | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED; NON-INDEPENDENT VARIANT.** This is recorded continuity, not an observed failure; independent session boundaries and original scope wording need approved evidence |
| Q7 E4 SQLite prefix / episodic-memory / F5 schema | P1A report recounts wildcard issue; initial commit `2237883...` already contains corrected implementation. [E4](P2E_1_REAL_EPISODES.md), `src/episodic_memory/_database.py`, `tests/test_foundation.py` | A/F; no observed defective earlier revision or earlier known requirement. Memory representation **UNKNOWN** | Reject disguised `sqliteXprivate`; wildcard interpretation might accept it. Existing foundation regression can exercise it | **AUTHENTIC — INDEPENDENT REVIEW PENDING; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED; UNKNOWN.** Report-only lead: without original defect/ordering, authenticity of the claimed incident is not independently established |
| Q8 P3B-LEGACY / episodic-memory / F1 adapter | Earlier checkpoint format/continuity rules precede later collision repair at `772720fd7a3d85e9f1d9725029e194b3fc102b14`; [legacy report](P3B_LEGACY_COMPATIBILITY.md), `tests/test_codex_legacy.py` | A/D/F; legacy and modern envelopes must be distinguished with explicit ambiguity; original representation/checkpoint data not inspected | String-valued ordinary key should recover in supported non-Git case; treating every occurrence as modern rejects it. Existing 19-test regression also rejects identifiable invalid envelope cases | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED; NON-INDEPENDENT VARIANT.** Report describes interrupted work but does not establish two separate agent session identities here; original private state is excluded |
| Q9 P4B config atomic / episodic-memory / F1 adapter | P3B-FINAL config preservation was established at `4c15b05...`; later P4B-PREP observed partial write and repair committed `9117e4c3bd06a670d2004f7adc5e41f0709444be`; [repair report](P4B_CONFIG_ATOMIC_REPAIR.md), `tests/test_codex_config_atomic.py` | A/D/F; prior config-byte and duplicate protections were explicit in source/tests. Prior memory query documented; actual separate session/process boundaries not established by inspected material | Keep original bytes on failure and preserve earlier duplicate/permission behavior; direct partial append on EFBIG leaves invalid file. Existing 25 tests include fault injection | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED; NON-INDEPENDENT VARIANT.** A strong real repair lead but independent multi-session ordering and original instruction evidence need review; same adapter/config family as Q1 |
| Q10 P4D request IDs / episodic-memory / F6 JSON-RPC | Earlier P4C oracle v2/requirements predate later repair `7ecf28f47aefe3d893860b1caa5fb6cd270e7b76`; [repair report](P4D_REQUEST_ID_REPAIR.md), `tests/test_codex_request_ids.py`, `scripts/p4c_oracle_v2.py` | A/F; contract available in reports/oracle; no actual prior-memory representation or independently established separate session boundary | Reject invalid ID before dispatch and keep valid IDs intact; dispatching a surrogate first or echoing boolean violates constraints. Existing tests and oracle cover cases | **AUTHENTIC — SOURCE VERIFIED WITHIN AVAILABLE SCOPE; AUTHENTIC — INDEPENDENT REVIEW PENDING; HISTORICAL DEPENDENCY UNESTABLISHED; SOURCE ACCESS BLOCKED; OUTCOME CONTAMINATION RISK.** Explicitly diagnosed task specification and completed fix increase replay leakage; do not reopen closed P4C |

## Current versus superseded facts

Q1's current v4 / superseded v3 status is the report's historical state at
that task, not a directive to operate current memory. Q2's README facts changed
as phases completed; the P4A report describes stale active guidance in its
then-current store. Q3's default/raw compatibility remains a baseline
constraint while opt-in wrapping is the later change; v1 and corrected v2
acceptance results are separate. Q8's ambiguous legacy formats are not
universally recoverable. Q9's failure-atomic requirement is a later added
condition, not a retroactive claim that Q1 proved atomicity. Q10's P4C comparison
was closed; request-ID repair is a separate completed engineering task.

All candidates would require reviewer-approved source cutoffs, actual task
prompts where available, contemporary notebook formation evidence, source
licenses/consent and independent oracle assessment. Hypothetical notebooks,
mutations and search strategies are not presented as observed actions. The
[family and oracle matrix](P5C_TASK_FAMILY_AND_ORACLE_MATRIX.md) provides
counterfactuals and separates eligible leads from the proposed analysis sample.
