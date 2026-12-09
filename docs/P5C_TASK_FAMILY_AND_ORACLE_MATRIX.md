# P5C-Q — task families and oracle feasibility

This is a retrospective, desk-based review; no mutants, replay environments,
new oracles or experiments were built or run. See the [candidate register](P5C_CORPUS_CANDIDATE_REGISTER.md)
for evidence, access classifications and primary eligibility. All episodes are
completed; original prompts, temporal ordering and later-outcome leakage need
independent review. No outcome below establishes that memory caused a decision.

| Family | Candidates | Reason for conservative grouping |
| --- | --- | --- |
| F1 adapter and configuration | Q1, Q2, Q8, Q9 | Related adapter, configuration and checkpoint evolution; Q2 is documentation. Different failure modes are not proof of independent task families. |
| F2 Click wrapping | Q3 | Different project and wrapping contract; project difference alone does not establish statistical independence. |
| F3 frozen benchmark contracts | Q4, Q6 | Both depend on the same P2A/P2B freeze and authorization boundary. |
| F4 scheduler harness transport | Q5 | Worker serialization and a synthetic scheduler fixture; the repair is real harness engineering. |
| F5 SQLite namespace | Q7 | SQLite reserved-name validation, currently a report-only incident lead. |
| F6 request-ID handling | Q10 | Transport ID validation, separate from F1 for this conservative initial mapping; reviewer must assess common influences. |

Six candidate clusters are not six qualified families. Q1 and Q3 are the two
provisional leads, in two provisional clusters and two projects; none is
independently qualified.

## Candidate-level counterfactuals

The dependency label concerns the **historical dependency**, not whether the
later code can be tested. A suggested mutant is a future reviewer proposal, not
an observed test result. Explicit inclusion in the later prompt is UNKNOWN unless
the complete approved prompt is available; a report summary is not the prompt.
All cited ordinary sources are potentially recoverable, without a measured search
cost. Prior failure and subsequent correction may be distinct in source or a
report; neither establishes the cause was forgetting.

| Candidate | Dependency; history in later specification | Counterexample, ordinary tests and existing evidence | Minimum independent oracle and gaps |
| --- | --- | --- | --- |
| Q1 | **Plausible**, prompt UNKNOWN. Preserving nonempty configuration and duplicate rejection materially constrains the later empty-file fix. | A fix that truncates existing nonempty TOML may pass an empty-file-only test yet lose configuration; predecessor source and later `tests/test_codex_config.py` cover aspects. The earlier empty-file failure and later fix are reported. | Independently freeze valid empty/nonempty/absent, duplicate and invalid TOML cases, unrelated-byte preservation and permitted paths; demonstrate sensitivity with truncation and duplicate-removal mutations. Review source cutoff, exact task, chronological evidence, and test contamination. Failure atomicity was not part of Q1's demonstrated contract. |
| Q2 | **Plausible** historical status dependency, but **INELIGIBLE** coding task; full prompt UNKNOWN. | A stale README can satisfy a superficial presence check; P4A's documentation properties and reports distinguish some errors. | A blinded, independently sourced status/omission oracle would be needed for documentation research; do not count it as a coding-family unit. |
| Q3 | **Plausible**, full prompt UNKNOWN. Existing default and raw-paragraph semantics constrain the opt-in change. | A solution passing new opt-in examples can still reflow a `\\b` raw paragraph or change default wrapping. Upstream formatting tests and the post-hoc v2 oracle cover parts; v1 and v2 results remain separate. | Freeze independently reviewed original default, opt-in, raw, whitespace and width contracts; negative and numeric width cases; restrict modifications and detect tampering. Verify mutations changing default and raw behavior. V2's width-60 correction followed v1's result and needs independent prospective registration/review; actual memory use is unobserved. |
| Q4 | **Unestablished**, prompt UNKNOWN. Hash freeze predates an observed changed file, but the knowledge and reason are unknown. | A formatting-only change breaks byte identity, even if semantic tests pass; existing hash verification can detect it. | Independently establish original order and constraint, authorized scope, frozen hashes, and cause-neutral expected outcome; a whitespace mutant is a possible sensitivity check. |
| Q5 | **Unestablished**, prompt UNKNOWN. A real harness fix involved a synthetic scheduler; evidence does not establish a prior-session dependency. | Sorting request mapping keys may hide a stale insertion-order scheduler even when other workers pass; later transport regression tests cover order. | Obtain earlier source and decision chronology; independently check order preservation, stale-worker rejection, valid-worker acceptance and mutation sensitivity. Do not treat the synthetic scheduler as a real user episode. |
| Q6 | **Unestablished**, prompt UNKNOWN. Earlier freeze and a later authorized extension exist, but relevant actual session boundary and knowledge are unknown. | Removing the smoke-only guard could make a campaign run while violating the original contract. Later campaign tests provide partial coverage. | Independent negative guard and permitted-campaign checks, frozen artifact validation and contemporaneous authorization; distinguish superseded scope from retained restrictions. |
| Q7 | **Unestablished**, prompt UNKNOWN. A report describes a defect but the initially committed implementation is already corrected. | An SQL wildcard or loose prefix check may allow a reserved-like name; `tests/test_foundation.py` offers a later check. | Obtain approved original defect and temporal evidence, define exact names and expected errors, test valid/invalid boundaries and mutation sensitivity. |
| Q8 | **Unestablished**, prompt UNKNOWN. Version ambiguity and repair are real but separately verified agent-session chronology is missing. | Treating any string key as a modern envelope can reject valid legacy state; an incomplete suite might check only malformed modern envelopes. | Independent version-specific positive/negative and ambiguity tests, no invented intent for ambiguous data; establish actual session order without private checkpoint contents. |
| Q9 | **Unestablished**, prompt UNKNOWN. Prior preservation and later actual partial-write failure are documented, but whether historical knowledge affected the later work is not. | Success-only tests can pass while injected short writes corrupt the original; existing atomic-write tests exercise failure paths. | Independently check original bytes, cleanup, replacement failure, concurrency boundaries and permissions, without assuming crash/power-loss guarantees. Verify source chronology and whether any earlier information materially constrained the fix. |
| Q10 | **Unestablished**, prompt UNKNOWN. Earlier request-ID rules and a later fix are documented; separate relevant sessions and dependence are not. | Valid-ID-only tests can pass while invalid boolean IDs reach a tool. Existing request-ID tests and frozen v2 oracle address cases. | Independent protocol review and mutation tests for exact ID values/errors, no dispatch, continued operation and non-regression; P4C remains closed. |

## Matching, source cutoffs and oracle handling

For any separately authorized retrospective replay, independently establish a
pre-task cutoff before revealing outcomes. Supply **both** conditions the same
legitimate repository, Git history, reports, task prompt and contemporaneous
notebook permitted at that cutoff; exclude post-task changes and answer-bearing
tests equally. Do not conceal then-available ordinary evidence to favor memory.
If only treatment receives a session-only fact, measure an **information-access
contrast**, not retrieval efficiency under matched information. An original
model may have encountered later public information through training; this
contamination cannot be ruled out by repository checkout isolation alone.

The independent oracle must be controller-owned, versioned and frozen before
any future run, use trusted deterministic tests, check modification boundaries,
and have reviewed fault-injection/mutation sensitivity. No proposed oracle is
independently validated here. Negative requirements, numeric values, obsolete
instructions and previous errors apply only where documented for that task;
inventing an applicable constraint would invalidate the evaluation.
