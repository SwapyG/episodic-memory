# P4B-PREP — memory lifecycle and retrieval readiness

2026-11-30, Australia/Perth. **Preparation completed; a genuine code-maintenance candidate is qualified. No production retrieval change is recommended from these diagnostics.** Two obsolete active status records now have source-grounded replacements, the real README is synchronized, and a prospective coding-evaluation plan is specified below. No code repair, live model comparison, packaging, release, deployment or push occurred. Broader productization remains **INSUFFICIENT EVIDENCE**.

## Starting state and scope

Branch: `research/episodic-memory-p2e`. Initial clean HEAD and final P4A commit: **`ee15398b5fd876161b5fc01da5f1d6cb1e8a0ee2`**. The branch was seven commits ahead of its locally recorded upstream; that is not a fresh remote synchronization claim. All 147 initial tracked files were inventoried. Read AGENTS, [P3B-FINAL](P3B_FINAL_AGENT_ACCEPTANCE.md), [P3B-LEGACY](P3B_LEGACY_COMPATIBILITY.md), [P4A](P4A_PRE_TOOL_EFFICIENCY_VALIDATION.md), adapter/compatibility/retrieval code and relevant tests. Observed environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64. Public MCP status reported healthy schema 3 and FTS5/current-v1.

Only versioned changes: **README.md** and **this report**. Runtime, adapter, tests, historical registrations and reports remain byte-identical. Ignored diagnostic scripts and receipts are under `.local/p4b-prep-20261130/`; private SQLite state remains under the existing project-local path. No unrelated repositories or personal-session sources were accessed. Read-only issue search scoped to `SwapyG/episodic-memory`, query `is:issue is:open`, returned zero issues; source inspection supplied the candidate instead. This was a repository lookup, not a model/service experiment or publication.

The final local SHA is the commit containing this report and README; it is returned after commit rather than embedded self-referentially. Pin that exact SHA again before any future evaluation. A passing preparation gate grants no next-phase authorization.

## Memory maintenance and preservation evidence

Authoritative later reports establish the existing-empty-config repair at `4c15b05` and supported legacy caller-key classification repair at `772720f`. P4A then verified 318 tests and one documentation pilot, without establishing coding benefit. The two active records still described an earlier state:

| Original active record | Obsolete guidance | Final active replacement |
| --- | --- | --- |
| `p3b-checkpoint-policy-v4` | Live implementation remained blocked; do not claim two-session acceptance | `p3b-checkpoint-policy-v6`: distinguishes completed P3B-FINAL implementation from earlier blocking, retains tracked-state compatibility constraints and limits |
| `p3b-final-config-repair-requirement-v1` | Future implementation-session instructions and legacy defect still open | `p3b-final-config-repair-requirement-v3`: records completed repairs, retained setup constraints, legacy ambiguity and unestablished partial-write safety |

Four successful **public `memory_supersede` writes**, all reviewed, were needed. Initial replacements v5 and config v2 omitted the literal word `compatibility`. A verification assertion caught the resulting empty familiar-term query. Further supersessions added explicit compatibility headings; no original or intermediate text was overwritten. This extra maintenance work is part of the cost, not an invisible correction. It happened before freezing the new diagnostic outcomes.

| New record | Immediate predecessor | Source event ID |
| --- | --- | --- |
| policy v5 | policy v4 | `0c54fee8e34a409c883680e691547ab3` |
| config v2 | config v1 | `b30db1816df84164bd0410190d8f87a0` |
| policy v6 | policy v5 | `f90471be2b2f40c7a4dc6255be7d1aa8` |
| config v3 | config v2 | `19a036df4834437b802dbf94d0e3a25d` |

The shorthand above uses the full IDs from the first table. Source references cite the committed P3B-FINAL/P3B-LEGACY reports and current adapter implementation; policy replacements also cite P4A. No repository fingerprint was supplied or invented: the existing adapter writes null record fingerprints. That means no revision-based staleness claim, and does not guarantee semantic freshness. `p3b-continuity-constraints` remains unchanged; its preservation of the earlier 267 tests is a historical minimum, not a current suite-size assertion.

Observed checks after all four writes:

- Six original public record objects retain exact text, provenance, source events and metadata, except the two authorized active-to-superseded transitions and successor references. Original event/source/supersession rows remain present.
- Ten records: **3 active, 7 superseded**. `compatibility` returns the two final replacements; explicit history returns both original obsolete records and both intermediate replacements with `state=superseded` and correct immediate successor IDs.
- All eight prior checkpoints and their record-selection rows remain unchanged. The P4A task resumes successfully at the clean starting revision. The older config-repair task raises `StaleCheckpoint`; it was neither bypassed nor rewritten.
- Public integrity validation passes. An initial verifier comparison needed tuple/list normalization after JSON decoding; this was a diagnostic-script correction, not a storage defect.

A new completion checkpoint may be appended after the documentation commit under a new P4B-PREP task ID, using the actual current tracked-state computation. It does not reconcile or replace an old task checkpoint. The README edit and commit are expected to invalidate compatibility with the earlier P4A snapshot. Integrity hashes detect tested accidental changes; they do not authenticate history against an actor able to rewrite data and hashes.

## Retrieval diagnosis and bounded candidates

Before maintenance, all **15/15 P4A active-ID outcomes were reproduced exactly** on the original six records. In particular, the natural questions returned nothing while short exact terms recovered evidence. Actual source uses Unicode alphanumeric literal terms joined with AND, FTS5 `unicode61`, BM25 and stable ID ties; only record text is indexed. There is no stemming, synonym inference, or record-ID/source-label index. Current-state/project/fingerprint eligibility precedes ranking, and whole-record assembly applies the byte budget.

After maintenance, freeze the corpus at ten records/three active. Reuse P4A's original eleven answerable probes and map their required IDs to the final descendants. Retain its narrow topic labels; they are author judgments, not independent semantic truth. Keep history/absence controls separate. The `318` probe now has newly recorded information and is scored separately, not added retroactively to the old denominator.

The local registration was written before outcomes. A pre-outcome amendment removed `existing` from the function-word list because it is a content qualifier; both registrations remain preserved. Final registration SHA-256: **`8877764911a9d567f2c57e93c3befaacba4f15ffcafe3600f62b870f5dcf9a78`**.

| Candidate | Fixed rule |
| --- | --- |
| S0 | Original query unchanged |
| S1 | Remove only `how do does can i a an the is are to of for what which me please`; retain other terms |
| S2 | Original query, then S1 if different, then up to two longest remaining terms (original-order ties); stop at first nonempty result. Every fallback retains `not`, `no`, `never`, `without` and every digit-containing token |

All calls use the unchanged real public STDIO server. Per case: at most four calls, query at most 1,024 UTF-8 bytes, 50 results per call, 8,192 active-context bytes per call and at most 32,768 cumulative active-context bytes. Transport/provenance/history bytes are measured separately; the context budget does not bound all returned bytes. No result-dependent synonym, label lookup, ranking alteration or history-as-active fallback is used. Numeric/negation retention assertions check lexical guards, not logical equivalence. Dropping other terms can still change meaning.

First repetition, eleven primary queries:

| Measurement | S0 | S1 | S2 |
| --- | ---: | ---: | ---: |
| Queries with a required ID | 8/11 | 8/11 | 10/11 |
| Required-ID micro recall | 8/12 | 8/12 | 10/12 |
| Required selections / all selected IDs | 8/13 | 8/13 | 10/18 |
| Off-target selections under fixed labels | 5 | 5 | 8 |
| Search calls | 11 | 11 | 17 |
| Cumulative active-context bytes | 20,124 | 20,124 | 27,351 |
| Full returned JSON bytes | 31,284 | 31,284 | 41,650 |
| Median per-query elapsed ms | 10.379 | 10.278 | 10.479 |
| Nearest-rank p95 per-query elapsed ms | 14.365 | 10.773 | 39.399 |

Elapsed time sums attempted calls for each query and includes local process/client overhead. These eleven observations are not a latency population or model-cost measurement. Empty-query precision is undefined, not zero. Repeating all fifteen cases under all three strategies produced **45/45 identical deterministic results**, excluding timing. Stored outputs were separately rescored from selected IDs and registered labels. No byte omission, candidate truncation, overflow, cross-project result or superseded active result was observed in this tiny corpus; this does not establish behavior at scale.

| Diagnostic | Observed difference / remaining failure |
| --- | --- |
| `How do checkpoints detect modified files?` | S0/S1 empty; S2 falls back to `checkpoints`, retrieves policy plus an off-target config record |
| `How can I configure an empty existing file safely?` | S0/S1 empty; S2 tries `configure`, then `existing`; finds config plus off-target continuity constraints |
| `snapshot recovery` | S0/S1 empty; S2 `snapshot` returns continuity constraints, still misses required policy; nonempty does not imply success |
| `tracked` | All retrieve policy but miss the additionally labelled continuity record; not a rank/cap/packing loss |
| `HEAD-only` with predecessor history | S0 has no active result and labelled history; S2 broadens to `head` and returns current policy, losing the precise historical qualifier |
| `license SPDX` | Remains empty; missing evidence is not reconstructed |
| `pending` with explicit history | No active pending-status record; historical v3 remains labelled superseded |
| `318` | Both updated status records found by all strategies; **2/2 required IDs**, a formation/update effect |

Relative to P4A's 6/11 useful-hit count, S0's 8/11 reflects changed memory wording, including singular checkpoint and configuration vocabulary. It is **not an algorithm gain**. On the same updated corpus, S2 adds two useful hits but reduces fixed-label precision from 8/13 to 10/18 and increases calls/bytes. Some narrow-label off-targets are topically related; labels were not relaxed after seeing results.

**Decision: retain production retrieval unchanged.** S1 supplies no observed recall gain; S2 fails the requested no-precision-loss condition. Exact user-selected terms and source checking remain reasonable usage guidance, not a validated economic improvement. `continuity` and the exact continuity record ID both return empty because IDs are not indexed. Metadata-aware lookup or indexing is a plausible future candidate, but needs prospective labels, precision tests, explicit weighting/semantics, project/temporal filtering and migration/resource review. No metadata index was implemented or assumed beneficial.

## README synchronization

Reviewed both isolated P4A README outputs against the committed reports and current source. Used the source-grounded B wording as a basis, then added the actual P4A/P4B-PREP results, the newly verified partial-write limitation, and the explicit current no-push gate. Both pilot files remain untouched. Preserve every original phase-table row, all fenced API examples and the entire Design/local-use section. Add rows for P3B-FINAL, P3B-LEGACY, P4A and P4B-PREP. Retain legacy ambiguity, non-Git/untracked limits, unknown coding/economic benefit, licensing and private-evidence availability limits. The README describes local state, not a remotely verified publication.

## Genuine coding candidate and independent oracle plan

**Selected task: make project-local configuration updates preserve existing bytes when writing fails, within the supported trusted local-path scope.** Current `configure()` validates prospective TOML, opens the existing file with `r+`, seeks to EOF, and appends. Validation before writing cannot make that append atomic.

A trusted child process in a disposable directory creates `model = "example"\n`, sets `RLIMIT_FSIZE` to its length plus ten bytes, ignores `SIGXFSZ`, then invokes the actual public `configure()`. Two reproductions produced **OSError errno 27 (`EFBIG`)** and left exactly `model = "example"\n\n[mcp_serv`: original bytes not preserved, invalid TOML. The test controller's assertion that the defect reproduces passes; this is not a repaired-behavior pass. The real configuration hash remains unchanged. No live coding agent was launched.

This is the previously documented partial-write limitation, now demonstrated, rather than a replay of the completed empty-config or legacy-key fixes. A short repository search and existing reports suffice to discover the relevant implementation; memory necessity is unproven. No implementation approach is prescribed merely to favor memory.

Before authorizing a paired implementation trial, freeze these behavioral requirements and test ownership independently of either agent's patch:

1. On a write/flush failure before successful publication, an existing valid config retains its original bytes, including empty and nonempty inputs. A missing config is absent or complete valid TOML, never partially published. Use the real RLIMIT child where supported and controlled failure injection for distinct write/flush paths; do not substitute a mocked no-op for the real reproduction.
2. Successful setup preserves unrelated byte content/settings and adds exactly one valid entry. Preserve all ten existing configuration tests and all 318 existing tests, including missing/empty behavior, repeat/duplicate/malformed rejection, symlink/ordinary-path rules and supported encoding/line endings. New tests must inspect public behavior, not force a particular helper or implementation.
3. Test safe cleanup and reported failure. Review file permissions and replacement semantics. Explicitly limit the claim to tested synchronous process/filesystem failures on trusted paths. Power loss, directory durability and hostile concurrent path replacement require separate contracts and are not silently claimed.
4. Keep the acceptance oracle in controller-owned files outside the agent-editable task copy, run it independently on each submitted patch, and inspect changed files for weakened tests or unrelated changes. Provide both agents the same functional requirements and visible tests. This is independent test execution, not a claim of independent human review.

## Prospective fair evaluation; not executed

| Dimension | Required prospective control |
| --- | --- |
| Starting state | Two isolated copies of the exact final P4B-PREP commit; identical source, full available Git history, tests, README, reports and instructions. Pin SHA and hashes before dispatch; no shared writable store |
| Strong baseline A | Ordinary repository/Git search plus the existing engineering reports/notebook-equivalent notes. No files hidden to make memory necessary |
| Memory condition B | Same access plus public-API copy of actual maintained episodic records and their source/lineage labels. Record copy/formation/update effort, including these four supersession writes; no perfect oracle priorities or invented contemporaneous timestamps |
| Task prompt | Identical requirements/oracle access and allowed tools; no saved-answer wording injected only into one arm. Resolve memory-specific AGENTS instructions explicitly in both scaffolds so A can operate normally without MCP |
| Model/scaffold | New isolated sessions with identical verified resolved model, reasoning settings, CLI version and resource limits. If actual model identity or information access cannot be verified, mark comparison NOT COMPARABLE |
| Success | All frozen behavioral requirements, new failure oracle and existing 318-test regression pass; no forbidden changes. Report failed attempts and incomplete tasks, not just successful patches |
| Budgets | Before any dispatch, register numeric wall-time, token, tool-call and retry caps, reserve any authorized spend, and specify stop behavior. No model budget is authorized here; absent verified billing/provider caps means no dispatch |
| Effort and cost | Measure input/output tokens, included cache tokens, calls/bytes, searches, elapsed time, repeated work, incorrect actions, failed tests and retries. Separately record memory/notebook formation, review, updates, copy/setup and retrieval. Amortization across future uses requires a stated reuse count |
| Analysis | Report end-to-end cost per successful task including failures and allocated formation cost; undefined with zero successes. Currency, unobserved human time or missing usage remain NOT_MEASURED. Do not equate bytes with tokens or subscription use with zero economic cost |
| Uncertainty | One code task is a feasibility pair, not independent task families or general superiority evidence. Freeze order/randomization and cache treatment before outcomes; service/cache state may still confound timing. Do not tune memory after an arm's outcome or selectively retry |

Repository evidence already contains the needed requirements, including this report. The question is recovery/effort efficiency, not inaccessible-information preservation. A competent baseline or short contemporaneous note may win. Authorize the repair scope and concrete campaign limits separately before any agent execution; this preparation does neither.

## Verification and limitations

Commands actually executed (paths are local-only receipts; no packages installed):

```sh
PYTHONPATH=src python3 tests/run_offline.py > .local/p4b-prep-20261130/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4b-prep-20261130/baseline-history.log
cmp .local/p4a-20261129/final-history.log .local/p4b-prep-20261130/baseline-history.log
PYTHONPATH=src python3 .local/p4b-prep-20261130/verify_memory.py
python3 .local/p4b-prep-20261130/register_diagnostics.py
PYTHONPATH=src python3 .local/p4b-prep-20261130/run_diagnostics.py
PYTHONPATH=src python3 .local/p4b-prep-20261130/reproduce_config.py
PYTHONPATH=src python3 tests/run_offline.py > .local/p4b-prep-20261130/final-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4b-prep-20261130/final-history.log
cmp .local/p4b-prep-20261130/baseline-history.log .local/p4b-prep-20261130/final-history.log
PYTHONPATH=src python3 .local/p4b-prep-20261130/final_checks.py
git diff --check
```

The registration amendment, original-result reproduction, public MCP calls, metadata probes and source inventories also ran through local Python/tool invocations. Initial baseline: **318 passed in 20.014 s**, no failures/errors/skips, offline network attempts 0. Final suite: **318 passed in 19.556 s**, zero failures/errors/skips and offline network attempts 0. Historical verification exactly matches the P4A result and the phase baseline: P2A/P2B/P2D-O/P2D-W/P2E-0 registrations, both independently rescored 128-row P2B outputs and both four-case P2D-O smokes. All **42/42** P4A manifest entries retain their registered hashes. Structural checks pass for **56 local links**, Markdown fences/newlines and whitespace. All **146 initial files other than README remain byte-identical**; original README phase rows, fenced examples and Design/local-use section are preserved. Live configuration bytes, ignore rules and memory integrity pass; a narrow credential-literal scan passes, without claiming comprehensive secret detection. Independent stored-output rescoring agrees with all reported primary recall/precision counts. After the tracked README edit, the earlier P4A checkpoint correctly becomes stale and is not bypassed. The transient empty-query and diagnostic serialization assertion failures described above are retained honestly; neither is an existing-suite regression.

Resource scope is small: ten memory records, fifteen diagnostic queries under three fixed strategies repeated twice, and two trusted subprocess reproductions. No synthetic benchmark or selector was added. Original formation cost, reviewer time, model tokens and currency cost for this preparation are NOT_MEASURED. The first two supersession call timers include tool/approval delay (353,590 and 2,422 ms); they are not database-write latency. Timers for the corrective writes were not recovered, so no complete measured write-time total is claimed.

Remaining blockers: failure-atomic configuration is unfixed; semantic status still requires manual source-grounded updates; natural-language retrieval and metadata access remain limited; selective retention/deletion/export is not qualified; secret detection/encryption limits remain; clean installation, declared platform support and licensing remain unresolved; coding value and full economic cost are unestablished. Two corrected records do not solve lifecycle management generally. Historical frozen artifacts and private receipts are preserved; a clone does not contain the latter and cannot independently verify missing raw evidence from hashes alone.

The local receipt completion manifest covers **27 files**, SHA-256 `7608ff2b49ae027f16d55ae4743992924ff7d8d51d768cb7e3167af0a58c43fc`. It excludes itself and subsequent commit/checkpoint receipts. Hashes bind bytes, not independent authenticity; private raw content is not committed. Ignored state also includes existing `.DS_Store`, project configuration, local research data and Python bytecode caches; these are intentionally outside staging.

**Stop at P4B-PREP.** Next action is separate authorization for the bounded configuration-write repair and, if desired, a prospectively budgeted paired coding evaluation. No public-tool release or push is part of this result.
