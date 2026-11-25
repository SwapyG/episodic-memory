# P2E-3 research decision and verification report

2026-11-25, Australia/Perth. **Overall decision C — INSUFFICIENT OR INCOMPLETE SOURCE. REAL TRACE PENDING.** No authentic approved multi-session export was supplied. Repository evidence and passing import tests do not close that source gap. This phase completes source-readiness documentation only; zero authentic traces imported, zero real episodes newly qualified, no comparison or new infrastructure.

## Git baseline and read-only GitHub verification

Initial branch: **`research/episodic-memory-p2e`**. Initial HEAD: **`f0976046b6c0325f90f398d2b5385c6df0b644e5`**. No tracked edits, staged changes, nonignored untracked files or unresolved merge. Upstream: `origin/research/episodic-memory-p2e`, initially at the same SHA. Local `master` remains at `985df27b0744d68954b4ac54bdb3ae01dc59f12f`, reported nine commits behind its cached upstream; it was not switched or modified.

Configured origin fetch/push URL: `https://github.com/SwapyG/episodic-memory.git`. Actual read-only `git ls-remote --symref` returned:

```text
ref: refs/heads/master HEAD
f0976046b6c0325f90f398d2b5385c6df0b644e5 HEAD
f0976046b6c0325f90f398d2b5385c6df0b644e5 refs/heads/master
f0976046b6c0325f90f398d2b5385c6df0b644e5 refs/heads/research/episodic-memory-p2e
```

**REMOTE P2E-2 BASELINE VERIFIED.** The initial sandbox call could not resolve GitHub; the approved read-only retry succeeded. No fetch, merge, reset, rebase, amend or publication was used. This observation verifies the remote tip at query time, not a new push. The new P2E-3 instruction explicitly prohibits publication, overriding the earlier standing synchronization instruction. README, AGENTS and roadmap remain unchanged because this phase authorizes only the four documents below.

Git history confirms P2E-2's seven source/test/document files were committed in **`17397668d3aaaf2326a8ff7492ce7b1fdcd71df1`**, recorded 2026-11-24T18:18:09+08:00; the status update is initial HEAD, recorded 2026-11-25T15:09:41+08:00. Those seven files match the original commit byte-for-byte. All four P2E-1 documents match **`623682cf36c9d6cdbc72cc350500d784536a6a2a`**. Recorded commit times do not establish original session chronology.

## Authorized sources, disposition and evidence needs

The [source permission inventory](P2E_3_SOURCE_PERMISSIONS.md) is the access authority for this audit. The supplied phase brief, relevant current-repository source/Git/tests, requested reports and specifically named historical verification inputs are permitted. No personal account/session archive inspection was inferred from filesystem access. The attachment is not an authentic development-session recording.

Read AGENTS, all four P2E-2 documents, P2E-1/P2E-0 reports, the P2E-1 source-byte register, the existing historical verification helper and relevant verifier/importer implementations. Used actual historical artifact files with existing verification APIs. Named P2E-1 original logs/diff were checked against their registered hashes for preservation; no newly authorized original interaction content was extracted from them. No private source content or original conversation is included in this commit.

The [episode inventory](P2E_3_EPISODE_INVENTORY.md) distinguishes earlier documentary leads from newly qualified episodes. The [information matrix](P2E_3_INFORMATION_RECOVERABILITY.md) marks decision-time context unresolved. H1 preservation, H2 recovery efficiency and H3 supersession need are not established by new evidence. H4 ordinary engineering remains a plausible alternative for prior documented defects, not a new causal conclusion. Forgetting is not inferred from a failing test.

Strong repository/Git and notebook controls plausibly recover or preserve some documented constraints, but no actual agent performance or comparative cost is assigned. A missing research export is not proof that the original agent lacked information. No retrospective notebook or perfectly selected memory is constructed. All authentic trajectory cost fields are NOT_MEASURED; current suite durations are verification measurements only.

No authentic trace normalization/import/reopen or source-specific redaction was performed. Existing synthetic importer tests still run as required regression checks. These tests are not authentic trace imports and do not qualify a real episode. Source schema mapping, redaction effects, actual chronology and completeness remain untested on authentic evidence.

## Created files

Exactly four new documentation deliverables; no original file is modified:

- [P2E_3_SOURCE_PERMISSIONS.md](P2E_3_SOURCE_PERMISSIONS.md): permissions, access boundaries and smallest useful export/Git request (REQ-01).
- [P2E_3_EPISODE_INVENTORY.md](P2E_3_EPISODE_INVENTORY.md): zero qualified cases, prior lead limitations and explicit epistemic labels.
- [P2E_3_INFORMATION_RECOVERABILITY.md](P2E_3_INFORMATION_RECOVERABILITY.md): before-attempt source matrix, H1–H4, control challenge, missing costs and future feasibility gate.
- P2E_3_RESEARCH_DECISION.md: this decision and observed verification.

Ignored verification logs and a hash inventory under `.local/p2e3-20261125/` are local audit aids, not empirical session data or commit content. No new module, test, synthetic benchmark, selector, model integration or dependency.

## Verification commands and observations

Environment observed: Python 3.14.5 (Clang 21.0.0), SQLite 3.53.4, `macOS-27.0.1-arm64-arm-64bit-Mach-O`. Commands from repository root:

```sh
git status --short
git status --porcelain=v1 --untracked-files=all
git rev-parse HEAD
git branch -vv
git remote -v
git diff --cached --stat
git log -3 --format='%H %aI %s'
git show --stat --oneline 17397668d3aaaf2326a8ff7492ce7b1fdcd71df1
git ls-remote --symref origin HEAD refs/heads/master refs/heads/research/episodic-memory-p2e
PYTHONPATH=src python3 tests/run_offline.py > .local/p2e3-20261125/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p2e3-20261125/baseline-history.log
```

Preflight suite: **240 tests passed in 14.336s; zero failures/errors/skips; Network audit attempts: 0.** This includes all 24 P2E-2 trace tests and P2E-0 tests. No baseline tests were altered. Historical checks also passed before documentation work. No preservation gate failure occurred.

The historical helper invokes actual P2A `verify_freeze(load(manifest))`, P2B `audit` and both `verify` calls, P2D-O `audit` and both smoke `verify` calls, P2D-W `catalog`, and P2E-0 `load`. P2B verification checks completion-manifest bytes, independently rescores stored outputs and recomputes derived tables; it does not execute a new campaign. Registrations were not regenerated or modified.

| Artifact/check | Observed identity/result |
| --- | --- |
| P2A frozen protocol | `1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33` |
| P2B registration | `3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055` |
| Each stored P2B run | `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`; 128 rows, 5 files, independent_rescore=True, 256 timing samples |
| P2D-O registration | `623c5a427eac6cdb4116cac57b64e56abc2acd8559ce3385da609a49afedf96b` |
| Each stored P2D-O smoke | `a56e33821ff3c941d3304c5115d666688f47b8eb632f78cb4d0833cbcda73529`; 4 cases, 2 files verified |
| P2D-W registration/catalog | `e3f4495765baa85c6dde6070e77a828caf75cb8e0e1ff9242ae16ca762ff379d`; 3 pilots |
| P2E-0 registration | `94091ebc328d03d5eae6fdbdc67303eef25925e9e232eeadda4b9746e614bfb9`; p2e0-1 |
| P2E-1 documentary provenance | All 18 named source-byte hashes match actual files; all 4 documents match their original commit |
| P2E-2 committed package | All 7 original phase files match their original commit; 24 existing trace tests pass as part of the complete suite |

The preservation inventory contains 158 existing files: all 127 tracked files plus 31 named prior research artifacts. Its scope is explicit; it is not a search of undisclosed session archives. Hashes identify bytes, not source authenticity or temporal completeness. P2E-1 and P2E-2 have no separate historical benchmark-registration lock; their exact committed bytes and tests are checked rather than inventing a registration.

## Stop/go, review and next permission

Final verification commands, after drafting all four deliverables:

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p2e3-20261125/final-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p2e3-20261125/final-history.log
git diff --check
```

Observed final suite: **240 tests passed in 14.313s; zero failures/errors/skips; Network audit attempts: 0.** Final historical verifier outputs match the identities/counts above. `git diff --check` exited 0 without output. An inline Python structural check read `.local/p2e3-20261125/before.json`, recomputed each SHA-256, checked exact four-file untracked scope/no original diff/no staged files, resolved all Markdown links in the new documents, and checked balanced code fences, trailing whitespace and narrow credential patterns. Observed: **PASS — 158 preserved files; 4 new documents; 12 local links; fences/whitespace/narrow credential scan; no original edits or staged files.** Untracked documentation was checked explicitly because ordinary `git diff --check` does not cover it. These checks are not an independent privacy or scientific-validity review. Documentation-only work adds no dummy tests or runtime changes.

**C — INSUFFICIENT OR INCOMPLETE SOURCE** is the single overall scientific decision. A requires a qualified source-grounded episode; B requires credible observed recovery difficulty; D requires reviewed real episodes that show no material problem. None follows from absent original evidence. No new methodological/security defect was established to justify E. Missing authentic inputs suffice for C.

**EXTERNAL REVIEW PENDING.** No independent review, model campaign, causal experiment, novelty claim or memory-superiority claim. Original permissions, session boundaries, before-attempt revision/state, actual consultations and cost observations remain unresolved. Existing hashes/importer tests do not solve these gaps. No API/model spending or untrusted patch execution occurred.

REQ-01 requests one specifically approved, sanitized original excerpt spanning an earlier requirement and a later session's task/actions/verdict, with original IDs/timestamps where available, omitted-interval/redaction declarations and the corresponding pre-attempt Git revision/dirty-state evidence. A successful simple-control recovery is acceptable. Authorize bounded inspection and local import explicitly; do not authorize an entire account scrape. Publication, any comparison and P2E-4 remain separate decisions.

This phase permits one local commit of only these four documents after final verification. Its exact SHA and final worktree state are returned after creation; a commit cannot embed its own SHA. No push is authorized or performed. The remote-verification claim concerns the P2E-2 baseline, not publication of P2E-3.
