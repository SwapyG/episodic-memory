# P2B campaign extension and analysis plan

Approved scope: the existing 32 cases, all four frozen baselines, exactly two repetitions, seed 0. No regeneration, extra cases, policy changes, budget adjustments or scoring changes. This document is written and hashed before held-out execution. The parent P2A lock, specifications, implementation and smoke-only CLI remain unchanged. `python -m episodic_bench.campaign` is a separate entry point; its campaign lock explicitly extends only the allowed execution scope. No inference, network, model or agent task success is measured.

## Audit and registration

Validate the supplied existing manifest and parent lock first. Require 6 train, 8 dev and 18 test cases; 16 disjoint families with two horizons each; exactly nine test families. Existing oracle, contamination and budget validators remain authoritative. All 159 earlier tests must pass unchanged. Record a clean committed P2A baseline. The new campaign lock binds that baseline, the parent protocol hash, dataset hash, ordered case IDs, baseline versions, two repetitions, seed 0, this plan and the extension source/tests. Hashes provide accidental-change detection, not authentication.

The campaign uses the same fixture builder, visible-only policy input, native payloads, ranker, 50-candidate cap, seed-rotated order, scoring and source identity construction as P2A. It copies the small orchestration loop because the frozen runner deliberately rejects a full campaign. The original guard is never bypassed or monkeypatched. A fresh database is built per case. Fresh-process recovery is shared across policies and applies only to the two dev recovery cases.

## Endpoints and comparisons

Export all 128 baseline/case observations, including six inapplicable pairs. Use the frozen macro and micro formulas with exact numerators/denominators and null undefined values. Report all metrics, not a composite winner. Report all cases, train/dev/test separately, and the common-applicable subset separately (30 cases; both pinned-overflow cases excluded). Test results have 18 paired conditions in nine independent families. Export per-family summaries and short/long pairs; do not treat repetitions or horizon variants as independent samples. No significance tests, confidence intervals, power claims, winner selection or post-hoc metric weighting are planned.

Additional descriptive endpoints: status counts and overflow/applicable rate; actual serialized bytes/budget per successful payload; macro occupancy and summed bytes/summed budgets over successful payloads only. Failed outputs have undefined occupancy, never artificial zero. Timing uses the original adapter scope, after ingestion, with uncontrolled OS caches. Report median and nearest-rank p95 nanoseconds over applicable repetitions, with sample counts; repeated measurements are dependent. No isolated-engine, cold-cache, prompt-cache, token or economic claim follows.

## Failure attribution

After all timed policy calls for a case, query eligible lexical record IDs using the identical literal parser, project/state/revision filters, BM25 order and BINARY ID ties. This bounded diagnostic reads at most 512 IDs and verifies its first 50 against public retrieval. It is never passed to selection and is outside latency samples. It does not generate an unbounded context. Save the list for reproducible failure attribution.

For each required ID not exactly preserved, attribute in precedence order: inapplicable contract; explicitly unavailable source; full-history/mandatory overflow; invalid/ineligible source; lexical nonmatch (including empty query); ranking exclusion at candidate cap (rank >50); packing loss within considered candidates; recency packing loss for B1. Returned but nonfaithful required evidence is a fidelity failure. Report candidate-cutoff rank separately from packing: these diagnostics locate loss but cannot establish a causal counterfactual policy improvement. For B0 there is no ranked selection; every eligible record is retained or the entire output overflows. B3 shares B2 lexical ranking and can differ through native omission bytes, packing and pinned contracts. Report selected irrelevant IDs and native omissions, required bytes and budgets for every row. No tuning follows these observations.

## Execution and integrity

Run two separate processes into new directories. Compare deterministic result bytes and analysis, keeping variable timing artifacts separate. Independently rescore stored outputs in another process without executing selection. Verify complete case/baseline/repetition coverage, metadata, hashes, summaries, applicability, exact bytes and completion-manifest file hashes. Outputs use exclusive creation and never overwrite even incomplete runs. Record exact commands, Git HEAD/dirty/worktree hashes, Python, SQLite and platform. Rescoring verifies predictions against the frozen oracle, not that a malicious caller actually executed a policy. Whole-run independent reproduction provides additional execution evidence.

Stop after P2B report. Future algorithms, expanded datasets, agent experiments or paid work require separate approval.
