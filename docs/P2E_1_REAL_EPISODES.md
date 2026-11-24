# P2E-1 genuine development episode register and review packet

Audit completed 2026-11-24 (Australia/Perth). Scope: this repository, its Git objects and existing local research records only. No external accounts, personal chat archive, other repository or new synthetic task. **EXTERNAL REVIEW PENDING.** This packet distinguishes actual development of a benchmark from the synthetic scenarios inside that benchmark.

## Evidence standard and chronology

A failing test log establishes an observed implementation outcome, not why a developer made the mistake. A later report can describe a cause but is not the original instruction or investigation transcript. Hashes identify bytes, not authentic authorship or temporal completeness. Git commit times below are recorded metadata, not proof of the time of an uncommitted incident. Directory dates and report dates are labels, not independently timestamped session boundaries. No file modification time is used as an event clock.

The final P2E-0 commit is `f5100839464a20934244b497135e95250f630ea0`, recorded 2026-11-23 17:13:43 +08:00. Consolidation commits often occurred after the development they describe; do not backdate the incidents from those commits.

## E1 — Frozen context source reformatted, then restored

**Actual requirement:** preserve registered source bytes while doing P2D-W work; AST equivalence does not satisfy the freeze. This requirement predates the interruption and is recoverable from AGENTS.md, the P2A lock and its verifier.

**Original artifacts:** `.local/p2dw-20261123/baseline.log`, `context-formatting-approved.diff`, `full-tests-current.log`, `full-tests-restored.log`, and `restored-verification.log`. The [P2D-W report](P2D_W_REPORT.md) recounts the interruption and approved repair. Current source is [context.py](../src/episodic_memory/context.py); [runner.verify_freeze](../src/episodic_bench/runner.py) checks exact hashes.

**Observed order:** baseline 198 tests passed; a saved diff shows formatting changes; a later 208-test run records 3 failures and 17 errors, including `frozen implementation or specification changed`; restored-source run records 208 tests passing. The report links restoration to explicit approval. The original approval transcript and the action that caused reformatting are not archived in the inspected project evidence: **SOURCE EVIDENCE REQUIRED** for actor, intent, original interaction and exact interruption timing. Do not infer that an agent forgot the rule or that a restart caused the edit.

**Commit relationship:** context source was introduced in `aec94d6cce490d4372a6b9f1bffbcf97be17a3bf` (recorded 2026-11-21 19:10:19 +08:00); the P2A lock was committed in `090d11d8f1dd884b62c6667188f9d85ad3fb1a62` (2026-11-21 21:36:32 +08:00). The formatting excursion was not committed. The incident report was later consolidated in `f90a1de422b83bfb9e5806828944cd48e72e456f` (2026-11-23 16:45:24 +08:00). Thus the report commit is not the offending edit.

**Consequence:** a real verification blockage and an additional restore/retest cycle. Log wall times are observed test durations, not a recovery-time measurement. Original registered bytes remained in Git. No unique vanished historical fact is identified.

**Classification:** no meaningful memory failure established. It is a constraint-enforcement/workspace-change incident whose cause is unknown. A notebook reminder might help a reader; a formatter exclusion or freeze check might also prevent it. Neither counterfactual was tested.

## E2 — Scheduler qualification lost input mapping order

**Actual requirement:** preserve dictionary insertion order through worker transport so a stale insertion-order scheduler can be distinguished from the required lexical tie rule. The task being qualified is synthetic; the implementation bug and repair in the harness are genuine local coding work.

**Original artifacts:** `.local/p2do-20261123/qualification-1.log` records the stale scheduler unexpectedly passing (`True != False`), 197 tests and one failure. `qualification-2.log` records a subsequent syntax error and 173 reported tests including a failed test-module import. `qualification-3.log` records 198 passing tests. Registration receipts retain the initial and repaired file hashes. Current [runtime.py](../src/episodic_coding/runtime.py) explicitly avoids canonical sorting for worker requests; [test_coding.py](../tests/test_coding.py) includes `test_worker_transport_preserves_input_mapping_order`.

**Order and time:** the initial registration receipt contains `2026-11-22T21:27:33.240367+00:00` (2026-11-23 05:27:33.240367 +08:00), labeled before outcomes. Repair receipts and numbered logs support the stated order, but do not timestamp each edit. Initial hash `59d26bcc4351d25000349b33dafdfaa06f3b9dcb9ebc2104f34292341bde6022`, intermediate `19218772a01354b70fbb3f9b7b7e5553ff8b4df404269f5d74f027ba2674e3f7`, final `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b`. The complete intermediate runtime source and original reasoning transcript were not identified: **SOURCE EVIDENCE REQUIRED** for exact pre-repair implementation/reasoning, beyond hash identity and the retrospective report.

**Commit relationship:** `5dce6e1af2335767ad2768bebb2ab423edfd4b7d` (2026-11-23 16:35:32 +08:00) consolidates the already-corrected source/tests/report. It does not preserve the intermediate bug as a prior Git revision. The [P2D-O report](P2D_O_REPORT.md) explains sorting keys as the cause; that explanation is consistent with the regression/current code, but is not a recording of the initial investigation.

**Consequence:** one bad implementation was initially accepted by the qualifier, followed by a failed repair import and then a passing corrected suite. These are related steps of one development episode, not three independent memory cases.

**Classification:** no meaningful memory failure established. This is a representation/transport defect and ordinary debug cycle. Nothing shows that a previously known order constraint was unavailable or forgotten. Search and the regression encode the answer now; retrospective availability must not be misrepresented as availability before the first diagnosis.

## E3 — P2B expanded execution scope while preserving P2A's guard

**Actual requirement:** run the approved 32-case campaign without weakening the frozen P2A train/dev smoke guard, policies or scoring. [P2B_CAMPAIGN.md](P2B_CAMPAIGN.md), [campaign.py](../src/episodic_bench/campaign.py), [runner.py](../src/episodic_bench/runner.py), both locks and [test_campaign.py](../tests/test_campaign.py) directly encode this distinction.

**Order/commits:** P2A commit `090d11d8f1dd884b62c6667188f9d85ad3fb1a62` precedes P2B registration commit `985df27b0744d68954b4ac54bdb3ae01dc59f12f` (2026-11-22 19:39:59 +08:00). The latter adds a separate entry point; the old runner still rejects test/full-campaign selections. Original P2B result directories and current independent rescoring corroborate completed controlled execution. Reports were consolidated later at `94e50162a323d6e8087ceeba35a6604a196739a7` (2026-11-23 16:24:01 +08:00).

**Consequence:** continuity of an earlier constraint through a scope extension is visible in committed code and tests. No observed wrongful execution or forgotten requirement is established. The original user authorization transcript is not an archived project artifact: **SOURCE EVIDENCE REQUIRED** to independently verify its exact wording/time. The approved scope is recorded in the plan/AGENTS/report, not invented here.

**Classification:** no meaningful memory failure. This is a successful documented continuity example, not a retrieval failure. Old P2A-only stop instructions are historically superseded in scope, while frozen-byte/policy preservation remains current. A reader must distinguish these, but the repository already explains it.

## E4 — Schema-prefix validation correction (report-only lead)

[P1A_REPORT.md](P1A_REPORT.md) says LIKE's underscore wildcard could conceal `sqliteXprivate` and was replaced by GLOB. Current [database code](../src/episodic_memory/_database.py) and [foundation tests](../tests/test_foundation.py) preserve the rule/regression. Commit `223788313d2fbcbbd98533a91e75803523c72395` (2026-11-18 11:05:37 +08:00) already contains the initial project/P1A implementation; the report is dated 2026-11-17. Neither date establishes the exact correction time. An original defective source revision, diagnostic log and earlier instruction establishing prior knowledge were not identified: **SOURCE EVIDENCE REQUIRED**.

This is a plausible actual debugging lead, not a source-complete memory episode. Primary classification: no meaningful memory failure established; the necessity of historical context is unproven. Do not promote a retrospective bug-fix sentence into an independently observed failure or invented forgotten decision.

## Rejected evidence and external-review packet

The task stories in P2D-O/P2D-W/P2E-0 are synthetic and are not additional real episodes. Checkpoint subprocess crashes are controlled test fixtures, not observed lost coding sessions. Repeated verification logs document required regression gates; they do not establish costly rediscovery or unnecessary retries caused by poor memory. No model/token/search trace in these records establishes a recovery-efficiency effect.

This document is the review packet for E1–E3, with E4 retained only as a source request. Review without executing new candidate code:

1. Inspect cited original logs/diffs, then compare the later report; separate observed failure from inferred cause.
2. Use `git show <commit>:<path>` and the listed commit chain to establish which constraints were already available at the incident cutoff. Do not use future repairs as a no-memory baseline's inputs.
3. Reconcile artifact hashes with the source register below. Local logs are ignored, not included in an external Git checkout; obtain an explicitly approved evidence export before external review. Do not publish them automatically.
4. Request the original session/command evidence only if authorized; do not infer actor behavior from reports or harvest personal chat logs.
5. Decide independently whether each episode required historical recall, or whether source/tests/Git were sufficient. Reject a memory-causality interpretation unsupported by the original inputs.

**EXTERNAL REVIEW PENDING.** No independent reviewer has evaluated this packet. Scope completeness is limited to the authorized repository and its present records; absence here is not proof that a transcript never existed elsewhere.

## Source-byte register

SHA-256 of inspected bytes at audit completion. These file hashes differ from registration-object hashes quoted above. Tracked sources are also available at the final P2E-0 HEAD; ignored evidence needs a separately supplied local packet. Hashes do not authenticate the source or prove when a log was created.

| Source | SHA-256 |
| --- | --- |
| `.local/p2dw-20261123/baseline.log` | `f47c6e61b309156b27fba93dd3466574b47958cd0519995a7fcbc08eb7c05134` |
| `.local/p2dw-20261123/context-formatting-approved.diff` | `60daddedd8db4df1af69752bac5d92623ca2926c1048c82f8a4157ce62b30957` |
| `.local/p2dw-20261123/full-tests-current.log` | `128d44f47a6f85ee5abf959add8d4af6f408c26e6cf48a7100a99a08c9fda5c0` |
| `.local/p2dw-20261123/full-tests-restored.log` | `8c9e673a6daad77de698460f855c248060e0771b7b826d100634cf117405558d` |
| `.local/p2dw-20261123/restored-verification.log` | `0d12d67a9d6d5342dc5df701a94eb4a9cef8bdacb539f29db17bf8a826737f76` |
| `.local/p2do-20261123/qualification-1.log` | `157289671bf5be26e49b5caf36450e3f2ccd6f93976783e09472a2ffa4460e02` |
| `.local/p2do-20261123/qualification-2.log` | `63486bc7bb965ab61c6ca08c7bc9c79c6889f41acb8da08316b4baf9ceb6e8e6` |
| `.local/p2do-20261123/qualification-3.log` | `b8cdbf4e53ad6efd4f67947969918c47ac915e43784304ff5fb87514382696ca` |
| `.local/p2do-20261123/registration-before-outcomes.json` | `23b176e0948cd86a429daa5e2cc06f6cbc0a81049bc10ba87a56be59f0d342e2` |
| `.local/p2do-20261123/registration-repair-before-outcomes.json` | `76e9a672c146b15fdeb9cb75f296fa710e2b8faff9a81fe2cfcec60080987f26` |
| `.local/p2do-20261123/registration-syntax-repair-before-outcomes.json` | `fe6a8fb30c6555931d3ff43747c1af849af50d484f12915250a0bdbdc8d0554b` |
| `docs/P2D_W_REPORT.md` | `3474f6e669a2940e9887a4d9db272476a813f1146bff33d40168036a5b7c1245` |
| `docs/P2D_O_REPORT.md` | `fac0004812807dc970122f76cf6d3acfa505de0c3831743ac5c98af7f74f2b6f` |
| `docs/P2B_CAMPAIGN.md` | `6f840a2220c2b193d5472385091562f6be68fe77babf598f6328a768af8df629` |
| `docs/P1A_REPORT.md` | `597e4a4da5039d87820e1937a36e37837d1c78ac3b4270914663612452466c3b` |
| `src/episodic_memory/context.py` | `5917a1d337f2253d63d210e9bb0c91d4df89cb3fa9895d8f8e5f7c33b668ac4a` |
| `src/episodic_coding/runtime.py` | `3e631af8c229905a93e0c09bb86f82581f9915af536b313d0c790f4abda845de` |
| `tests/test_coding.py` | `256a8617547c5f5230177f4ccd6925fdf298025b283067d6359170e05e795675` |
