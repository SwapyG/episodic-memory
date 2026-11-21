# P2A benchmark specification — p2a-1

Status: offline harness protocol, frozen before any held-out comparative evaluation. This phase permits small train/development smoke checks only. It does not evaluate agents or establish research hypotheses H1–H8. The broader benchmark protocol's scripted-agent work, retention/export tools and six later baseline proposals are not authorized here. This authorization selects four memory-only baselines and takes precedence. Task-success floor, effect margins, sample-size power and inference/cache economics remain undefined and cannot support confirmatory conclusions.

## Manifest and visibility boundary

`python -m episodic_bench generate --out PATH` generates canonical JSON from the frozen synthetic-1 generator. Every case carries ID, dataset version, family, template group, split, seed, difficulty, failure-mode labels, applicable baselines, visible input, independent oracle declarations, and a SHA-256 content hash. The dataset has its own hash. Paths must remain in this repository; use an ignored `.local` directory for artifacts. Outputs never silently replace files or directories.

Visible input contains only target project, task query, current fingerprint, exact byte budget, caller-pinned IDs, chronological source events/record annotations, and optional caller continuation state. Events explicitly identify project/episode and record kind/polarity/state/revision/supersession. Record text is exactly the event payload; no extraction is performed. All IDs are caller identifiers, not relevance flags. Policies receive an immutable serialized VisibleCase and a populated store: no required/relevant IDs, expected wording, conflict groups, difficulty, split or family labels are passed to selection. The oracle/scorer is a separate module from policy execution. This is a code boundary, not an adversarial process sandbox.

Oracle fields independently declare required evidence IDs, required constraint IDs, relevant IDs, exact expected wording, unavailable IDs, conflicting groups, expected mandatory overflow, and exact recovery output. Source sentences and expected sentences are separately hand-authored in the generator; validation compares them without executing retrieval or assembly. Mutating a source without updating its declared truth fails validation. This catches inconsistencies, not jointly wrong specifications or every semantic error. No LLM judge or semantic inference is used.

## Frozen workloads and splits

32 cases: 16 disjoint families, each with 8 and 80 distractor events. Events are distributed across episodes in groups of four. The largest case has 83 source events and up to 21 episode labels. A seeded local PRNG supplies nuisance identifiers only. Primary evidence is introduced first, replacement/conflict evidence midway, and irrelevant statements accumulate afterward. These sizes test harness scaling mechanics; they are not a claim to model production horizons.

| Split | Families | Stressors |
| --- | --- | --- |
| train (6 cases) | timeouts, symbols, revision | Exact numeric values; file/symbol identity; current versus stale/provisional evidence. |
| dev (8 cases) | negation, recovery, overflow, unicode | Negated early constraint; fresh-process checkpoint/replay; explicitly pinned mandatory overflow; Unicode and escaping overhead. |
| test (18 cases, execution disabled) | decision, conflict, lexical_gap, lexical_trap, namespace, empty, absent, crowded, unresolved | Cross-episode revision/supersession; conflicting numeric statements; low query overlap; high-overlap distractors; same-ID foreign project; empty query negative control; never-observed evidence; insufficient budgets and candidate caps; unresolved opposing constraints. |

All size variants of a family/template remain in one split. Filler templates differ by split. Validation rejects cross-split family/template reuse and cross-split source/expected text token-set Jaccard similarity >=0.8 after lowercasing and removing numeric distinctions. Repeated signatures are deduplicated before pairwise checks. This is a deterministic contamination guard, not proof against semantic paraphrase leakage. Common JSON schema and runtime mechanisms are shared intentionally; no learned model is trained in this phase. Developers can inspect synthetic held-out definitions, so these are held-out evaluation groups, not secret data or a strong contamination-resistant public benchmark.

Impossible `absent` cases retain a required ID absent from visible sources: recall is necessarily zero, not silently excluded. Empty-query negative controls require no evidence; undefined recall remains null. Conflicting groups require all declared sides; no winner is chosen. Caller pins exist only in overflow cases and are declared in visible input separately from oracle requirements. Other policies are inapplicable on these contracts. No oracle-required IDs are supplied to B3 as pins in ordinary cases.

## Resources and freeze

Budgets are 4096 bytes ordinarily, 600 for crowded/Unicode cases, and 1 for mandatory overflow. Every baseline accounts for its entire serialized native envelope. No unbounded full-history diagnostic is run. Query <=1024 UTF-8 bytes; result cap 50; manifest <=8 MiB/64 cases; each case <=512 events, event text <=8192 bytes; selected required IDs <=50; experiment <=4 selected train/dev cases, exactly two repetitions, configuration seed 0. Runtime resource limits are unchanged. These are smoke execution limits, not a scientific sample-size design.

`benchmarks/protocol.json` freezes version, dataset hash, baseline IDs/versions, resource limits, implementation file hashes (including unchanged runtime), and the three normative P2A specifications. Its own hash excludes only its hash field. The runner verifies this lock before execution/rescoring. Edits require an explicit new freeze before any later evaluation; no automatic refreeze CLI exists. Hashes identify content; they do not authenticate a malicious owner.

P2A cannot run the test split or a full campaign. Selection errors fail before database preparation. P2B needs separate approval and a reviewed campaign design; do not remove the guard as routine upkeep. No policy tuning or runtime modification based on smoke results is allowed.

## Execution and reproducibility

Fixture setup uses public event/record/checkpoint APIs. In a tightly scoped setup-only patch, synthetic event UUIDs are deterministically derived from visible-input bytes and append ordinal; ingestion time is fixed. No ranking, eligibility, packing, transaction or schema logic is patched, and the patch ends before baseline execution. Stable source identity is necessary for byte-identical bundles across independent fixture builds. This fixture adapter is not a production feature and must not be used concurrently with other application writers in the same process.

Each case gets an independent temporary schema-3 database. All policies see the same final eligibility state and chronological evidence. Baseline order rotates by declared case seed; two repetitions use the same database. Recovery is a shared runtime diagnostic in a separate fresh, socket-denied process, not a memory-policy advantage. Actual API replay is compared to independent expected state and later event text.

Deterministic `results.json` includes dataset/protocol hashes, immutable configuration, baseline versions, case seeds, Git HEAD, dirty marker, source/spec/test working-tree hash, Python/SQLite/platform information, outputs, byte counts, scores and aggregate denominators. It excludes elapsed time. `observations.json` binds raw nanosecond latency samples to the result hash and labels cache conditions. Reproducibility means identical semantic result bytes for unchanged provenance/configuration; latency observations are inherently variable and never fabricated as deterministic.

The runtime/configuration is model-independent. There are no agents, model calls, embeddings, summaries, NLI, external datasets or paid dependencies. Agent task success, tokens, monetary savings and provider cache behavior are NOT MEASURED.
