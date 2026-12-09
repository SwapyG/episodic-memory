# P5C-Q — sanitized execution receipt

Assessment date: 2026-12-08, Australia/Perth. Scope was local, read-only
inspection of authorized project/report evidence plus four new documents. No
model/agent session, external request, paid service, memory call, checkpoint,
database reset, oracle edit, executable mutation, push or publication was
performed. Additional direct monetary expenditure: **AUD $0**. This is not a
claim about subscription opportunity cost or unobserved external activity.

## Starting state and sources

Research repository: branch `research/episodic-memory-p2e`, HEAD
`4c894b607fac8daa2617a96ae2dadcf04edec712`. Existing tracked modifications
included `AGENTS.md`, `README.md` and the P4G/P4I documents; prior untracked
research reports, tools and tests were preserved. Approved Click checkout:
branch `pilot/p5b-click-3016`, HEAD
`08b803cf32ceb2ae6a772c62d5da42757a897d44`, with pre-existing modifications
to `CHANGES.md`, `docs/documentation.md`, `src/click/formatting.py` and
`tests/test_formatting.py`. Neither checkout was assumed clean.

Sources inspected included the requested P5C-F, P5C design, P5B closure,
P3B-FINAL, P4A, P2E-1 and P2E-3 reports; P3B-LEGACY, P4B and P4D reports;
the relevant source, tests and local Git history. The candidate register and
matrix cite specific evidence. Reports are not independent verification of
their underlying session receipts. Private transcripts, credentials, original
memory database contents and unrelated repositories were not inspected.

## Representative exact commands

The following non-destructive commands were run; this is a representative
command record, not a complete reconstructed shell transcript:

```sh
git status --short --branch
rg --files docs | rg 'P5C_CORPUS|P5C_TASK_FAMILY'
git show e6152837e5fe8eab125a4a3cd407f66af3acf50b:src/episodic_memory_codex/__init__.py
git show 4c15b05:tests/test_codex_config.py
git show 08b803cf32ceb2ae6a772c62d5da42757a897d44:tests/test_formatting.py | rg -n -C 3 'basic_functionality|\\b'
```

The last command ran in the Click checkout; the others ran in the research
repository. The permitted prompt and relevant reports were read with local
file-reading commands, and additional bounded Git/source searches were used.
No complete command transcript was retained, so an exhaustive listing cannot
be independently reconstructed. No test suite or existing frozen oracle was
executed during this documentation-only assessment.

## Integrity and limits

Before changes, a local in-memory SHA-256 inventory covered the tracked and
untracked, nonignored regular files visible via Git: 190 research-repository
files and 179 Click files. HEAD, branch, Git status and tracked diff were also
captured. The comparison after creating the four deliverables checks all
original inventoried file bytes and reports newly visible files; it does not
prove integrity of ignored files, all filesystem metadata, concurrent activity,
or files outside these inventories. The two specifically authorized frozen
oracle files were separately hashed before and after:

| Artifact | SHA-256 |
| --- | --- |
| `.local/p5b-20261205/test_acceptance_v1.py` | `513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883` |
| `.local/p5b-oracle-v2-20261208/test_acceptance_v2.py` | `fa4bef9ebabbc6b946280b49d30fc965c5d7f13acddb2eb8f32163ec68bed74e` |

The P5B results remain historical: v1 22/23 and corrected v2 23/23, as reported
in the prior verification, not rerun or reclassified here. Original private
session evidence is not approved for this assessment; the absence of those
sources leaves chronology, full prompts and memory use unverified. No actual
permission-denied error was observed in the operations reported here. The prior
P5C-F PATH warning is historical and was not retried; no escalation was used.

Final verification found no changes among the 190 and 179 original inventoried
files, unchanged HEAD/branch and tracked-diff hashes in both checkouts, exactly
four added nonignored research files and no added nonignored Click files. The
two oracle hashes matched the table. `git diff --check` exited 0 in each
checkout. A local Markdown check of the four new files found zero broken
relative links and balanced code fences. These checks do not inspect every
ignored artifact, validate every factual claim or replace independent review.

Four new deliverables are `P5C_CORPUS_CANDIDATE_REGISTER.md`,
`P5C_TASK_FAMILY_AND_ORACLE_MATRIX.md`, `P5C_CORPUS_QUALIFICATION_DECISION.md`
and this receipt, all in `docs/`. No commit was made.
