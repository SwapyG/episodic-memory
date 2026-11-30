# P4A — real-world efficiency and pre-tool readiness

2026-11-30, Australia/Perth; pilot and diagnostic receipts retain the run-directory date 2026-11-29. **Verdict: INSUFFICIENT EVIDENCE for productization on efficiency grounds.** Both conditions completed one authentic, user-approved README-maintenance task. Memory was used successfully, but the ordinary repository/report workflow also recovered every required fact. This is documentation-work evidence, not a code-implementation comparison, proof of memory necessity or commercial differentiation. No product-code change, further live run, release, push or P4B follows.

## Verified starting state and prospective protocol

Branch `research/episodic-memory-p2e`; initial clean HEAD and last successful commit `772720fd7a3d85e9f1d9725029e194b3fc102b14`. All 146 tracked files were inventoried. Read AGENTS, README, [P3B-FINAL](P3B_FINAL_AGENT_ACCEPTANCE.md), [P3B-LEGACY](P3B_LEGACY_COMPATIBILITY.md), adapter, checkpoint compatibility/types/store, retrieval, context assembly and relevant tests. Source behavior was inspected, not inferred from reports alone. Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64; installed `codex-cli 0.169.0-alpha.11.1`, authenticated ChatGPT login. No installations or API fallback.

Actual project STDIO MCP reported healthy schema 3 and FTS5/current-v1. Six records existed: three active, three superseded; lineage v1 → v2 → v3 → v4 was intact. Seven checkpoint rows remained in their original tasks. The latest config-repair checkpoint is `p3b-final-config-repair-post-commit`, generation 2; resume correctly returned `StaleCheckpoint` against the newer source revision. No continuation of that task was needed, so no reconciliation, overwrite or fabricated historical checkpoint was performed. The project-local MCP launcher/root and ignored configuration were verified.

Before new diagnostic queries, a versioned local protocol fixed measurements, missing-data treatment and stopping rules. Before either model turn, the task, oracle, prompts, initial revision, settings and budgets were registered. The 13 historical outcomes were already known: their replay is explicitly retrospective. The 15 additional queries are source-labelled engineering probes, not a held-out benchmark. No frozen research contract was changed.

Memory-level measures: useful active-record hits / answerable queries; required-ID recall; relevant returned IDs / all returned IDs; empty results; explicit history labels; omissions; exact UTF-8 context/tool bytes; client latency; writes and maintenance. Undefined precision/recall stays null. These topic-relevance labels do not certify temporal truth. Workflow measures: independently checked task completion, stale-instruction mistakes, observable source/search calls, input/cached/uncached/output tokens, elapsed time, failures/rework, and formation/maintenance cost. Cached input is a subset of total input. Currency cost and causal attribution of model tokens to MCP remain **NOT_MEASURED**.

Budgets: one live process per arm, A then B, 240 seconds each, no failed-model retry or paid API fallback. Existing 1,024-byte query, result and adapter context limits remain. Diagnostic context ceiling was 32 KiB. Both agents had identical public oracle/objective, full repository and Git history, same installed client default model selection, medium reasoning setting, workspace-write sandbox and disabled native memory/apps/plugins/subagents/web. The resolved server model identity was not exposed in the retained events; exact model identity equivalence is therefore **unverified**, despite identical requested client settings. This limits causal comparability.

## Why the historical searches missed

The retained P3B-FINAL Session A receipt supplies the actual queries, order and returned IDs. All 13 active-result lists were reproduced against the authentic record text/state available then. The later config-repair requirement was excluded from that historical reconstruction because A wrote it after these searches. No old query was invented.

Source inspection found FTS5 `unicode61` over record **text only**. Unicode alphanumeric query terms are quoted and joined with **AND**. There is no stemming, synonym expansion or ID/source-label indexing. Empty query means no results. Eligibility filtering precedes BM25 ranking and the result cap; assembly then packs whole records. The ten historical empty results show no ranking, truncation or byte-budget loss.

| Actual historical query | Active records | Source-grounded explanation |
| --- | ---: | --- |
| `configure setup config` | 0 | Relevant setup memory had not yet been formed; none of these terms appeared in the eligible pool |
| `checkpoint continuity legacy` | 0 | AND requires every term; only `legacy` matched active text |
| `configuration` | 0 | No config memory then; no matching vocabulary |
| `continuity` | 0 | ID wording was not indexed; active text did not contain the term |
| `setup` | 0 | No relevant setup record then |
| `checkpoint` | 0 | Singular matched superseded v1/v2, correctly excluded; active v4 used plural `checkpoints` |
| empty string | 0 | Defined empty-query behavior, not record browsing |
| `compatibility` | 1 | Active v4; explicit history also returned superseded v3 |
| `constraints` | 0 | Record ID contained this word, but indexed text did not |
| `p3b` | 1 | Literal wording matched active v4 |
| `handoff` | 0 | Vocabulary mismatch with the available engineering records |
| `resume` | 0 | Only superseded v1/v3 matched; exclusion was correct |
| `Git` | 2 | Both active policy and continuity constraints matched |

Thus nonempty results were **3/13**, empty **10/13**. Multiple causes coexist: missing formation, literal vocabulary/AND semantics, repeated query reformulation, and correct historical filtering. The evidence does not justify blaming BM25 ranking or introducing embeddings.

## Current diagnostic set and temporal limitations

The 15 frozen probes covered natural language, exact terms, paraphrases, explicit predecessors, absent facts and conflicting historical status. Relevant-ID labels were derived from source before querying. Short IDs below denote policy v4 (`policy`), continuity constraints (`constraints`) and the config-repair requirement (`config`).

| Probe | Query | Active result / required topic result |
| --- | --- | --- |
| Natural checkpoint question | `How do checkpoints detect modified files?` | none / policy |
| Exact terminology | `compatibility` | config, policy / policy |
| Singular | `checkpoint` | config / policy |
| Plural | `checkpoints` | policy / policy |
| Paraphrase | `snapshot recovery` | none / policy |
| Related constraint | `tracked` | policy / policy + constraints |
| Older decision | `HEAD-only`, history v1 | no active; v1 explicitly superseded |
| Supersession | `compatibility`, history v1/v2/v3 | config, policy; all three history records superseded |
| Missing fact | `license SPDX` | none; no relevant memory exists |
| Conflicting historical wording | `pending`, history v3 | policy returned because it mentions replacing pending status; v3 labelled superseded |
| Exact constraint | `frozen` | constraints / constraints |
| Vocabulary variant | `configuration` | none / config |
| Exact setup term | `config` | config / config |
| Natural setup question | `How can I configure an empty existing file safely?` | none / config |
| Missing latest status | `318` | none; later completion was not recorded in memory |

Useful hit rate **6/11 answerable queries**; required-ID micro recall **6/12**; labelled relevant selections **6/10 returned active records**; empty results **7/15**. Empty precision is undefined, not zero. Four probes concern history or absence rather than current required IDs. The `pending` result is related background, not proof that the system asserted work is pending; narrow ID labels should not be mistaken for an independent semantic judge. Explicit history requests returned **5/5 requested predecessors** correctly labelled superseded. No omissions or cap/overflow errors occurred. Context sizes ranged **252–2,110 bytes**. Across 15 single observations, median search latency **9.274 ms**, nearest-rank p95 **15.058 ms**; no population-performance claim.

The prospectively paired natural/synonym versus exact-term probes show an existing usage remedy: `checkpoints` and `config` recover records missed by their longer questions or variants. This does not repair missing information or outdated status.

**Two of three active records contain outdated current-status guidance.** Policy v4 still warns against claiming two-session acceptance after P3B-FINAL supplied it; the config-repair requirement still calls the legacy defect open after P3B-LEGACY repaired the supported case. Those records retain useful historical constraints but have null repository fingerprints and were never explicitly superseded for later status. `active` and `stale=false` are not semantic truth guarantees. This is a demonstrated maintenance/update gap, separate from lexical recall and checkpoint compatibility. Original records were deliberately not revised during evaluation.

## Strong controls and authentic task qualification

Only one unresolved eligible task was selected: the actual main README still described P3B-R, 289 tests and two unfixed defects, while committed later reports established P3B-FINAL and P3B-LEGACY. The user explicitly approved **“Use README maintenance pilot.”** Previously completed config and legacy repairs were not replayed as supposedly new coding work. No defects, hidden historical answers or conversations were fabricated.

| Condition | Operational definition / comparability |
| --- | --- |
| Ordinary repository baseline | Full source, tests, Git history and project instructions; no episodic output |
| Engineering-note control | Existing dated engineering reports available normally to both arms; no perfect hindsight notebook was created. Combined with repository access as the strongest feasible run A; a separate maintained-notebook condition was not measured |
| Native Codex memory | **NOT COMPARABLE** as a distinct baseline: installed feature listing showed `memories` stable/false; no authorized, isolated comparable corpus/formation history was established. It was disabled in both arms, not assumed unavailable in all clients |
| Episodic condition | Same repository/report access plus actual existing MCP implementation and a public-API copy of all six original records, retaining exact wording, states and supersession relationships |

Two independent local Git clones, with no shared writable object store, began at the exact initial SHA and identical 146 tracked-file hashes. Both retained complete available Git history. Remotes were removed; no ordinary repository evidence was hidden. The B store was an isolated copy using the existing persistence format, not a new backend: six authentic records/events, zero checkpoints. Provenance explicitly identifies copying; no false session timestamps or checkpoint continuity were claimed. Neither agent received the other's output. Baseline MCP was disabled and invoked no memory tools. B's tools used its own copied repository/store.

The public, fixed oracle checked 12 documentation properties: README-only tracked edits, both completed phases/current 318 count, removal of obsolete gap claims, report links, retained historical rows, new rows, valid links, explicit ambiguity, no-push/local scope and formatting. Both could inspect it. Separate controller review checked source accuracy, historical scope, stale-instruction handling and absence of superiority/readiness claims. This is not blinded independent human review or an executable coding-task oracle.

## One paired live result

An initial launcher preflight failed locally with `invalid transport` for the disabled MCP entry (PID 12445, 0.034 s, zero events, no model turn). A valid transport definition was supplied while retaining `enabled=false`; both configurations were checked before dispatch. A follow-up read-only validation command initially used exec-only flags and was corrected. The original registration and a pre-model amendment preserve these setup defects. **Two actual model turns then ran once each; neither was retried.**

| Measurement | A: repository + reports | B: repository + reports + memory |
| --- | ---: | ---: |
| PID | 13047 | 15551 |
| Thread | `01a227c4-e206-7101-95a0-60603766b75f` | `01a227cc-5f38-7303-b337-747fe629c644` |
| Exit / timeout | 0 / no | 0 / no |
| Independent mechanical acceptance | **12/12** | **12/12** |
| Source-review checklist | Passed | Passed |
| Final observed stale-status mistakes | 0 | 0 |
| Elapsed process time | 108.208 s | 88.849 s |
| First completed authoritative-report read | 12.297 s | 12.078 s |
| First README edit | 42.468 s | 51.500 s |
| Shell command events | 14 | 15 |
| Repository search-bearing command events | 4 | 3 |
| MCP calls / errors | 0 / 0 | 8 / 0 |
| Memory searches / empty | 0 / not applicable | 7 / 1 |
| File-change batches | 4 | 2 |
| Failed shell commands | 1 | 0 |
| Model retries | 0 | 0 |
| Input tokens | 335,238 | 332,854 |
| Included cached input | 277,760 | 298,496 |
| Uncached input (subtraction) | 57,478 | 34,358 |
| Output tokens | 4,452 | 3,398 |
| Shell output UTF-8 bytes | 98,347 | 105,311 |
| MCP returned text bytes | 0 | 19,063 |
| Included active context bytes across searches | 0 | 9,964 |
| Currency cost / total cost per success | NOT_MEASURED | NOT_MEASURED |

Search-bearing command events contain `rg`/`grep`/`find`; compound shell commands count once, not as an exhaustive count of underlying operations. Tool-output bytes exclude scaffold/transport and are not model-token counts. Report-read and first-edit timestamps are observable proxies, not measured private reasoning or exclusive reconstruction time. No hidden reasoning was collected.

B genuinely called `memory_status`, then searched `P3B P3B-FINAL P3B-LEGACY checkpoint README status acceptance` (empty), followed by `compatibility`, `frozen`, `legacy`, `status`, `empty`, and `compatibility` with v3/v2/v1 history. Active records and labelled superseded predecessors were returned before its first edit. Search median/p95 client duration was **47.777/82.636 ms** across seven calls, including scheduling. B also read the primary reports, reread P3B-FINAL, inspected source/tests and produced current statements consistent with later evidence. No memory write, save or resume occurred in either live task.

A's failed command was its own extra preservation assertion, not the fixed oracle; it revised the README and passed that check afterward. Both independently reran the frozen oracle successfully. The controller confirmed all old phase rows, fenced examples and the entire Design/local-use section survived, with all other tracked files and the oracle unchanged. Both final outputs preserve the legacy ambiguity limitations. Neither agent reran runtime tests during this documentation-only task; the controller's separate 318-test checks establish repository regression status, not additional agent accomplishments.

**Observed difference, not causal benefit:** B finished 19.359 s sooner with 2,384 fewer total input tokens, but made 23 total shell/MCP calls versus A's 14 and returned **26,027 more tool-output bytes**. B's first edit was later, and both reached authoritative reports at roughly 12 seconds. A did extra preservation/rework, and B had more cached input. Fixed run order, uncontrolled service/cache state, unverified resolved model identity and one documentation task prevent attributing the elapsed difference to memory. There is no evidence that memory supplied a necessary fact unavailable to repository/report search, prevented a mistake that A made, or eliminated report rereading.

The copy/setup cost was **69.061 ms**, six memory-write calls, six events/records and a 135,168-byte store. This is measured copy cost, not original memory formation cost. Human review, original note/memory formation, future supersession work, reliable billing and marginal model cost are **NOT_MEASURED**. Existing formation effort must not be treated as free. Successful checkpoint save/resume overhead was not newly measured in this pilot; the real prior checkpoint correctly failed stale, and prior measurements remain labelled historical in the legacy report. No successful continuation was invented to fill that metric.

## Bottleneck and bounded improvement decision

The strongest demonstrated correctness risk is **active memory with obsolete status**, compounded by repeated broad literal searches. The existing workflow can address this without a new algorithm: use a small exact term, check source references/Git/reports after a miss or before acting, and explicitly supersede changing status when a task closes. Do not assume a retrieved active record overrides current instructions or later source evidence. This is recommended practice, not a measured workflow improvement; formation/update burden still needs prospective evaluation.

**No product-code change.** There is no controlled evidence here that an index, ranker or adapter change would improve end-to-end value. The existing query probes support documentation of literal semantics, not test-set tuning or speculative optimization. The two README patches remain separate ignored pilot outputs; neither is promoted into the original checkout under P4A's report-only staging scope. Main README synchronization remains outstanding, with this report recording the current result.

## Pre-tool readiness in the tested scope

| Area | Classification | Evidence / limit |
| --- | --- | --- |
| A. Installation reproducibility | NOT EVALUATED | Source-tree execution works; no clean wheel/install validation or packaging performed |
| B. Python/OS support | KNOWN LIMITATION | Observed Python 3.14.5/macOS arm64 only; declared 3.12+ and other OS support unverified |
| C. Native Codex MCP configuration | READY IN TESTED SCOPE | Real STDIO/tool calls work in installed client; disabled-entry transport setup failure retained |
| D. First use | READY IN TESTED SCOPE | Existing setup/config tests, including empty config; no independent novice study |
| E. Default storage | READY IN TESTED SCOPE | Project-local ignored SQLite; no server; no at-rest encryption |
| F. Project isolation | READY IN TESTED SCOPE | Existing cross-project tests; isolated copies/IDs; relocation is not transparent |
| G. Configuration safety | KNOWN LIMITATION | Preservation/duplicate/symlink tests pass; hostile concurrent replacement and partial write durability not established |
| H. Database upgrades | READY IN TESTED SCOPE | Existing explicit migration/rejection tests; no silent upgrade; legacy ambiguity remains |
| I. Missing/corrupt state | KNOWN LIMITATION | Typed fail-closed behavior tested; no automatic repair or universal recovery guarantee |
| J. Sensitive information | KNOWN LIMITATION | Review/regex/field guards and payload-free errors; not comprehensive secret detection or encryption |
| K. User control over memories | BLOCKER | No tested end-user selective deletion/retention/export workflow in the five-tool adapter |
| L. Observability | KNOWN LIMITATION | Actual events/usage/typed failures retained locally; provenance of temporal truth and currency attribution incomplete |
| M. Retrieval relevance | KNOWN LIMITATION | Exact-term success, natural-query misses and outdated active status observed |
| N. Resource limits | READY IN TESTED SCOPE | Existing byte/result/state/database/tracked-file bounds tested; no production-scale capacity evidence |
| O. Full-workflow overhead | NOT EVALUATED for coding benefit | One documentation pair measured; no representative coding efficiency or reliable monetary comparison |

At most five blockers for broader productization, ordered by user impact:

1. **Obsolete active guidance:** define and verify a practical source-grounded status-update/supersession workflow; two current records already demonstrate the issue.
2. **User data control:** demonstrate safe retention/deletion/export and clear sensitive-data limits before external use.
3. **Query usability:** document literal semantics and prospectively test whether users can recover required context without repeated vocabulary guessing.
4. **Unproven coding value:** select a genuine unresolved code task, a strong note/repository control, verified identical model conditions and a trusted behavioral oracle before another authorized comparison.
5. **Distribution reproducibility:** validate clean installation and explicitly supported environments, and resolve licensing before distribution. No packaging/release work was done here.

## Final verification, evidence and stop

Commands actually run include:

```sh
PYTHONPATH=src python3 tests/run_offline.py
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py
cmp .local/p4a-20261129/baseline-history.log .local/p4a-20261129/final-history.log
python3 .local/p4a-20261129/run_pilot.py a
python3 .local/p4a-20261129/run_pilot.py b
python3 .local/p4a-20261129/score_pilot.py
git -C .local/p4a-20261129/run-a diff --check
git -C .local/p4a-20261129/run-b diff --check
git diff --check
```

Baseline **318 tests passed in 19.221 s**; final **318 passed in 19.269 s**; zero failures/errors/skips and offline network attempts 0. Historical verifier outputs match exactly: P2A/P2B/P2D-O/P2D-W/P2E-0 registrations, both 128-row independently rescored P2B outputs and both four-case P2D-O smokes. No historical workload, scoring, runtime source or existing test changed. Public STDIO and subsequently exposed MCP tools both confirmed health and current/history retrieval. Configuration and the original database logical dump matched preflight throughout evaluation; existing checkpoint generations were preserved.

All scripts, prompts, copies, databases, raw events, queries, scored observations, timings and README patches stay ignored under `.local/p4a-20261129/`. Their availability is local; a clone cannot independently inspect missing raw receipts. Relevant SHA-256 identities:

| Artifact | SHA-256 |
| --- | --- |
| Initial measurement protocol | `a7eaed5fff345da8c8d3b5c71f6e9c6e1c646ac7578c1ccd18b5d4c173ec7d4d` |
| Frozen 15-query set | `8a0f540d8ee81b1a59b570e390ca882884496e098b6e0ddc25475365eff03f26` |
| Pilot registration | `b1955fb9134240923b33d937b2149de2f7df13c7745efa0e0a5c4742795fd5c4` |
| Pre-model setup amendment | `293133ea197a09384cf869de9d784d8d2910436c2a57da345f2d0c51c2528a9a` |
| A events | `342286aef65f1a44d9e75de3513e2ba299f607d7d579d886edd5901242dd4104` |
| B events | `d2e1da3371679fcd8921b7ee1e3a16155451843b439d0defe14a9a3ba8d718fe` |

Hashes establish byte identity, not independent authenticity. No private raw evidence is staged. Only this report is committed locally. A genuine P4A completion checkpoint may be appended after commit under its own task ID, as required by the current memory instructions; it is outside the pilot, does not replace the old seven checkpoints and is not live-agent continuation evidence. Its exact identity is returned separately.

Final structural checks passed for both local report links, Markdown fences/newlines, whitespace, exact new-file scope and a narrow credential-literal scan (not a complete secret detector). All **146 initial tracked files remain byte-identical**. Config/database/event/copy ignore checks passed. The local completion manifest verifies **42 files**, including registrations, observations and both README outputs: SHA-256 `76ba44add2c338e74df96ca90707b76d828fcc2a41aa60c70e2c8e089db7436e`.

Functional behavior and bounded reliability checks pass. Retrieval has measurable vocabulary and temporal-maintenance limitations. Full coding efficiency, economic benefit and commercial differentiation remain unestablished. **INSUFFICIENT EVIDENCE** is the productization decision, not a failed functional demonstration. The next authorization should specify one unresolved code-maintenance task and a fair formation/update procedure; no additional comparison or P4B is started automatically. No GitHub push under the explicit P4A scope.
