# P2B — controlled offline baseline evaluation

Date: 2026-11-22 (Australia/Perth). **P2B execution/verification gate PASSED locally.** Two independent complete campaigns and independent rescoring passed. All **172 tests passed**, including all **159 existing tests unchanged**. This is evidence about a small synthetic memory benchmark, not coding-agent task success, economic benefit, novelty or broad policy superiority. Stop after P2B.

## Observations and scope

On the 30 common-applicable cases, B2 and B3 each preserved **24/32 required evidence items** (case-macro **5/7**). B0 and B1 each preserved **13/32** (macro **11/28**). On the held-out test split alone, B2/B3 preserved **12/20** (macro **1/2**); B0/B1 preserved **8/20** (macro **3/8**). These are descriptive component metrics, not a selected winner. B3 shares B2's P1B lexical ranking; its different native packing/omission behavior is not a distinct retrieval algorithm.

Both lexical policies missed both low-overlap families, including relevant content despite available budget. Neither recovered the never-observed fact. B3's omission metadata caused one unpinned overflow at 600 bytes and reduced selected distractors in another case. Its lower irrelevant inclusion cannot be read independently of these losses. B0 overflows rather than returning partial history; B1 returns recent distractors at the expense of earlier requirements. No baseline modification followed these results.

## Clean baseline, audit and unchanged freeze

Initial inspection found completed P2A work uncommitted. The existing offline suite passed 159 tests in 2.964s, with zero network attempts. The P2A structural check passed 63 text files, 141 local links and 159 test methods. The verified work was committed locally as `090d11d8f1dd884b62c6667188f9d85ad3fb1a62` (`Freeze P2A offline benchmark harness and baselines`); `git status --porcelain` then returned no output. No push occurred.

The actual generator, validator, policies, scorer, runner, CLI, recovery worker and benchmark tests were inspected alongside all P2A normative documents and report. `validate` checked manifest/case hashes, source/oracle agreement, declared missing truth, current-state eligibility, exact recovery expectations and pinned applicability. Family/template isolation and the existing cross-split lexical near-duplicate screen passed. This is not proof of semantic contamination freedom.

| Pre-execution audit | Observed contract |
| --- | --- |
| Dataset | 32 cases, 16 families; exactly two horizon variants per family. |
| Splits | 6 train / 8 dev / 18 test cases; 3 / 4 / 9 disjoint families respectively. |
| Horizons | 8 or 80 distractors, at most 83 total source events; fixed original seeds. |
| Budgets | 26 cases at 4096 bytes, 4 at 600, 2 at 1. Native full envelope/omission bytes count. |
| Bounds | Existing validator: 8 MiB manifest, 512 events/case, 8192 bytes/event, 1024 query bytes. Observed largest event 60 UTF-8 bytes, largest query 14. |
| Candidates | B2/B3 cap 50 after eligibility; no backfill. B0/B1 enumerate the same eligible record pool without a lexical candidate cap. |
| Applicability | B0–B2 inapplicable on two pinned-overflow cases each; B3 applicable to all 32. Six inapplicable pairs, 122 applicable pairs. |
| Original CLI | Frozen Configuration rejects test/full-campaign requests before database preparation; unchanged tests verify this. |
| Oracle exposure | Only immutable caller-visible input reaches execute(); post-selection diagnostics and truth do not influence ranking or packing. |
| Registration | Separate extension, analysis plan and tests hashed and committed before the first held-out policy execution. |

```text
dataset version: p2a-1 / generator synthetic-1
dataset hash: c2aadb2eaebfa871ff3e208d5c6accf2d894e381dafb46e090236c15efc287cb
parent protocol hash: 1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33
P2B campaign hash: 3f821c4811d3ab2ab6c25ec0a403a8b6ddfbf2c2e517a4962f72ba9f37df4055
```

The existing `.local/p2a-20261121/manifest.json` was reused, not expanded or regenerated for evaluation. Unit tests still invoke the original deterministic fixture generator as before; synthetic deliberately incorrect outputs test validation and do not measure held-out policies. New actual policy execution tests use dev cases only. Both campaign runs used the same registered plan; no selective case reruns, budget changes or post-hoc scoring changes occurred.

## Extension and changed files

Added [campaign.py](../src/episodic_bench/campaign.py), [campaign_analysis.py](../src/episodic_bench/campaign_analysis.py), [test_campaign.py](../tests/test_campaign.py), [P2B_CAMPAIGN.md](P2B_CAMPAIGN.md), and [p2b_campaign.json](../benchmarks/p2b_campaign.json). Added this report and [P2B_CASE_RESULTS.md](P2B_CASE_RESULTS.md). Updated [AGENTS.md](../AGENTS.md), [README.md](../README.md) and [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md) for authorization, commands and stop gates.

The separate entry point accepts only the registered 32 cases, all four baselines, two repetitions and seed 0. It reuses frozen fixture preparation, visible inputs, policy execution, score/aggregate functions and identity construction. The small orchestration loop is duplicated because the original runner intentionally refuses full campaigns. The new rescorer checks complete 128-pair coverage and invokes the unchanged scorer; export/verification adds common/split/family tables, exact failure IDs, occupancy, timing coverage and derived-artifact validation. A bounded, post-timing lexical-ID diagnostic checks its first 50 IDs against public retrieval and never reaches selection. It is an analysis instrument, not a replacement ranker.

No existing runtime file, P2A benchmark source file, prior test, normative P2A document or `benchmarks/protocol.json` changed. Hash checks and byte comparisons against the baseline enforce this. No frozen contract change was needed; the explicitly approved extension changes execution scope only. No dependencies, packages, UI, agents, external services or deployments were added.

The extension and preregistration were committed before execution as `985df27b0744d68954b4ac54bdb3ae01dc59f12f` (`Register fixed P2B campaign and descriptive analysis before evaluation`). Both runs recorded clean Git state at that SHA. Subsequent reporting edits are outside the frozen implementation and do not rewrite execution provenance.

## Full descriptive comparisons

Each cell below is **macro exact fraction; micro numerator/denominator; defined cases/applicable cases**. Macro fractions are exact arithmetic renderings of the frozen mean of defined case ratios; no new metric is introduced. `undefined; 0/0` remains undefined, never zero or full success. Overflow rows have zero required recall when requirements exist, but no offered-record denominator. Inapplicability is excluded and reported explicitly.

### All 32 cases

| Metric | B0 | B1 | B2 | B3 |
| --- | --- | --- | --- | --- |
| bundle_stability | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 32/32; 32/32 |
| byte_budget_compliance | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 32/32; 32/32 |
| candidate_truncation_rate | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 | 491/15552; 61/202; 24/30 | 491/15552; 61/202; 24/32 |
| constraint_coverage | 9/22; 11/26; 22/30 | 9/22; 11/26; 22/30 | 8/11; 20/26; 22/30 | 2/3; 20/28; 24/32 |
| contradiction_coverage | 1/2; 2/4; 4/30 | 1/2; 2/4; 4/30 | 1/1; 4/4; 4/30 | 1/1; 4/4; 4/32 |
| fidelity_error_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/32 |
| irrelevant_rate | 58/65; 106/119; 13/30 | 143/150; 289/302; 30/30 | 1/6; 23/47; 24/30 | 1/11; 15/39; 22/32 |
| mandatory_overflow_correctness | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 | 1/1; 2/2; 2/32 |
| project_violation_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/32 |
| recovery_correctness | 1/1; 2/2; 2/30 | 1/1; 2/2; 2/30 | 1/1; 2/2; 2/30 | 1/1; 2/2; 2/32 |
| required_recall | 11/28; 13/32; 28/30 | 11/28; 13/32; 28/30 | 5/7; 24/32; 28/30 | 2/3; 24/34; 30/32 |
| stale_current_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/32 |
| superseded_current_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/32 |

### Common applicability: 30 cases

Exclude both pinned-overflow cases for every baseline. This gives 120 comparable baseline/case rows. B0–B2's denominators are unchanged; B3 now has the same required/constraint denominator. B2/B3 have equal recall, conflict coverage and strict-fidelity counts here; native metadata yields different offered-record populations and overflow rates.

| Metric | B0 | B1 | B2 | B3 |
| --- | --- | --- | --- | --- |
| bundle_stability | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 |
| byte_budget_compliance | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 | 1/1; 30/30; 30/30 |
| candidate_truncation_rate | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 | 491/15552; 61/202; 24/30 | 491/15552; 61/202; 24/30 |
| constraint_coverage | 9/22; 11/26; 22/30 | 9/22; 11/26; 22/30 | 8/11; 20/26; 22/30 | 8/11; 20/26; 22/30 |
| contradiction_coverage | 1/2; 2/4; 4/30 | 1/2; 2/4; 4/30 | 1/1; 4/4; 4/30 | 1/1; 4/4; 4/30 |
| fidelity_error_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/30 |
| irrelevant_rate | 58/65; 106/119; 13/30 | 143/150; 289/302; 30/30 | 1/6; 23/47; 24/30 | 1/11; 15/39; 22/30 |
| mandatory_overflow_correctness | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 | undefined; 0/0; 0/30 |
| project_violation_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/30 |
| recovery_correctness | 1/1; 2/2; 2/30 | 1/1; 2/2; 2/30 | 1/1; 2/2; 2/30 | 1/1; 2/2; 2/30 |
| required_recall | 11/28; 13/32; 28/30 | 11/28; 13/32; 28/30 | 5/7; 24/32; 28/30 | 5/7; 24/32; 28/30 |
| stale_current_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/30 |
| superseded_current_rate | 0/1; 0/119; 13/30 | 0/1; 0/302; 30/30 | 0/1; 0/47; 24/30 | 0/1; 0/39; 22/30 |

### Held-out: 18 conditions in nine families

All four policies are applicable to all 18 held-out conditions, so this split already has common applicability. Recovery and mandatory pinned-overflow correctness are undefined here because those families are in dev. Zero observed state/isolation violations apply only to offered records, not to missing evidence.

| Metric | B0 | B1 | B2 | B3 |
| --- | --- | --- | --- | --- |
| bundle_stability | 1/1; 18/18; 18/18 | 1/1; 18/18; 18/18 | 1/1; 18/18; 18/18 | 1/1; 18/18; 18/18 |
| byte_budget_compliance | 1/1; 18/18; 18/18 | 1/1; 18/18; 18/18 | 1/1; 18/18; 18/18 | 1/1; 18/18; 18/18 |
| candidate_truncation_rate | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 | 491/7776; 61/190; 12/18 | 491/7776; 61/190; 12/18 |
| constraint_coverage | 5/12; 7/16; 12/18 | 5/12; 7/16; 12/18 | 1/2; 10/16; 12/18 | 1/2; 10/16; 12/18 |
| contradiction_coverage | 1/2; 2/4; 4/18 | 1/2; 2/4; 4/18 | 1/1; 4/4; 4/18 | 1/1; 4/4; 4/18 |
| fidelity_error_rate | 0/1; 0/74; 8/18 | 0/1; 0/187; 18/18 | 0/1; 0/35; 12/18 | 0/1; 0/27; 10/18 |
| irrelevant_rate | 161/180; 66/74; 8/18 | 386/405; 179/187; 18/18 | 1/3; 23/35; 12/18 | 1/5; 15/27; 10/18 |
| mandatory_overflow_correctness | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 |
| project_violation_rate | 0/1; 0/74; 8/18 | 0/1; 0/187; 18/18 | 0/1; 0/35; 12/18 | 0/1; 0/27; 10/18 |
| recovery_correctness | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 | undefined; 0/0; 0/18 |
| required_recall | 3/8; 8/20; 16/18 | 3/8; 8/20; 16/18 | 1/2; 12/20; 16/18 | 1/2; 12/20; 16/18 |
| stale_current_rate | 0/1; 0/74; 8/18 | 0/1; 0/187; 18/18 | 0/1; 0/35; 12/18 | 0/1; 0/27; 10/18 |
| superseded_current_rate | 0/1; 0/74; 8/18 | 0/1; 0/187; 18/18 | 0/1; 0/35; 12/18 | 0/1; 0/27; 10/18 |

Train and dev remain descriptive controls, never pooled as independent held-out evidence. Their full metric tables, as well as all scopes above, are exported in each run's SUMMARY.md and analysis.json.

### Status, occupancy and overflow

Occupancy is actual serialized bytes / budget for emitted payloads only. Empty envelopes count their actual bytes; failed/inapplicable outputs have undefined occupancy. Exact summed bytes/budgets and the number of defined outputs are shown separately from overflow rates. High occupancy does not mean useful context.

| Scope | Policy | OK / overflow / required-overflow / inapplicable | Overflow/applicable | Occupancy macro | Summed bytes/budgets | Defined/applicable |
| --- | --- | --- | --- | --- | --- | --- |
| all | B0 | 13 / 17 / 0 / 2 | 17/30 | 34991/53248 | 34991/53248 | 13/30 |
| all | B1 | 30 / 0 / 0 / 2 | 0/30 | 7416719/9216000 | 88623/108896 | 30/30 |
| all | B2 | 30 / 0 / 0 / 2 | 0/30 | 2104619/9216000 | 17795/108896 | 30/30 |
| all | B3 | 29 / 0 / 3 / 0 | 3/32 | 651397/2969600 | 17648/108296 | 29/32 |
| common | B0 | 13 / 17 / 0 / 0 | 17/30 | 34991/53248 | 34991/53248 | 13/30 |
| common | B1 | 30 / 0 / 0 / 0 | 0/30 | 7416719/9216000 | 88623/108896 | 30/30 |
| common | B2 | 30 / 0 / 0 / 0 | 0/30 | 2104619/9216000 | 17795/108896 | 30/30 |
| common | B3 | 29 / 0 / 1 / 0 | 1/30 | 651397/2969600 | 17648/108296 | 29/30 |
| test | B0 | 8 / 10 / 0 / 0 | 10/18 | 21603/32768 | 21603/32768 | 8/18 |
| test | B1 | 18 / 0 / 0 / 0 | 0/18 | 743921/921600 | 54427/66736 | 18/18 |
| test | B2 | 18 / 0 / 0 / 0 | 0/18 | 1324339/5529600 | 12577/66736 | 18/18 |
| test | B3 | 17 / 0 / 1 / 0 | 1/18 | 1173911/5222400 | 12430/66136 | 17/18 |

B3's three required-overflow statuses are two correctly rejected pinned cases (438 required bytes vs budget 1) plus unpinned crowded-80 (2357 bytes of empty records plus omission envelope vs budget 600). The latter is not a mandatory-pin correctness success; that metric is undefined on unpinned cases. These failures return no usable payload. All applicable attempts satisfy the frozen byte-compliance definition, including fail-closed overflow; this is not evidence delivery success.

Strict fidelity_success is retained only as a diagnostic: all/common/test counts are B0 0/30, 0/30, 0/18; B1 0/30, 0/30, 0/18; B2 22/30, 22/30, 10/18; B3 22/32, 22/30, 10/18. It penalizes every irrelevant record and is structurally unfavorable to full-history inclusion. It is not used to choose a winner and is not agent task success.

## Paired family results and failure analysis

Each held-out family below is one independent analysis unit. Cells show required recall **short n/d → long n/d**; the two conditions are repeated measures, not independent tasks. The empty family is undefined for recall, leaving eight defined held-out family recall units. Equal-weight family means of the paired defined rates are 3/8 for B0/B1 and 1/2 for B2/B3. These are descriptive, without significance tests or confidence intervals.

| Held-out family | B0 | B1 | B2 | B3 |
| --- | --- | --- | --- | --- |
| absent | 0/1 → 0/1 | 0/1 → 0/1 | 0/1 → 0/1 | 0/1 → 0/1 |
| conflict | 2/2 → 0/2 | 2/2 → 0/2 | 2/2 → 2/2 | 2/2 → 2/2 |
| crowded | 0/1 → 0/1 | 0/1 → 0/1 | 0/1 → 0/1 | 0/1 → 0/1 |
| decision | 1/1 → 0/1 | 1/1 → 0/1 | 1/1 → 1/1 | 1/1 → 1/1 |
| empty | 0/0 → 0/0 | 0/0 → 0/0 | 0/0 → 0/0 | 0/0 → 0/0 |
| lexical_gap | 1/1 → 0/1 | 1/1 → 0/1 | 0/1 → 0/1 | 0/1 → 0/1 |
| lexical_trap | 1/1 → 0/1 | 1/1 → 0/1 | 0/1 → 0/1 | 0/1 → 0/1 |
| namespace | 1/1 → 0/1 | 1/1 → 0/1 | 1/1 → 1/1 | 1/1 → 1/1 |
| unresolved | 2/2 → 0/2 | 2/2 → 0/2 | 2/2 → 2/2 | 2/2 → 2/2 |

The [per-case appendix](P2B_CASE_RESULTS.md) identifies every missing required ID, loss category, irrelevant selected ID, overflow and budget. Complete selected IDs, source-bearing output payloads, all metric n/d values, omission lists and lexical ranks are in the exported artifacts. No invalid manifest/oracle contract was observed. Inapplicability, impossible evidence and expected overflow are not silently counted as policy delivery successes.

| Family / split | Observed failure or preserved behavior across short/long variants |
| --- | --- |
| timeouts / train | Exact 250 ms m000 retained by B2/B3 in both. B0 short retains it with d000–d007; long full-history overflow. B1 long loses it to recent d066–d079. |
| symbols / train | Exact file/symbol m000 retained by B2/B3; B0 long overflow and B1 long recency loss. File-symbol truth is required evidence but not labeled as a constraint. |
| revision / train | Current little-endian m000 retained by B2/B3. No old-rev/provisional proposal offered by any baseline. B0 long overflows; B1 long loses current evidence. |
| negation / dev | Exact “Do not enable telemetry in offline builds.” retained by B2/B3. B0 long overflow; B1 long loses early m000 and selects d067–d079. No negation was removed from a returned record. |
| recovery / dev | Both fresh-process recoveries exactly preserve continuation and later event replay, shared across policies. B0/B1 still lose m000 in the long condition via overflow/recency. Recovery correctness is independent of context usefulness. |
| overflow / dev | B0–B2 explicitly inapplicable. B3 correctly reports 438 required bytes against 1, no payload, in both variants. Recall 0/1 is expected under this impossible delivery budget; correctness metric passes 2/2. |
| unicode / dev | B2/B3 preserve exact accents, CJK, emoji and literal escape text in 445/600 bytes. B0 overflows both; B1 fills with newest distractor d007 or d079 and loses m000. |
| decision / test | Superseding SHA256 m001 retained by B2/B3 in both; old CRC32 m000 excluded. B0 long overflow and B1 long recency packing lose m001. No returned superseded record. |
| conflict / test | B2/B3 retain both m000 (7 days) and m001 (30 days) in both. B0/B1 lose both in long via overflow/recency. Keeping both is representation, not resolving the conflict. |
| lexical_gap / test | Query “request pacing” has no literal match to “Throttle outbound connections to twelve per minute.” B2/B3 return only 158-byte empty envelopes, losing m000 in both despite 4096-byte budgets. This is lexical nonmatch, not ranking or packing. |
| lexical_trap / test | Query “release” matches distractors, not m000 “Publishing requires signed manifests.” Both lexical policies miss m000 in both variants. Short: each selects d000–d007. Long: B2 selects d000–d012; B3 d000–d006, spending native bytes on omissions. 80 eligible distractors truncate to 50; the required record was never a match, so its loss is lexical rather than cap-caused. |
| namespace / test | B2/B3 retain alpha m000 internal-gateway, excluding same-ID beta public-gateway and foreign-only. B0/B1 short include target-project distractors; long overflow/recency loses target m000. Global FTS statistics are not claimed isolated. |
| empty / test | No required evidence; recall undefined. B2/B3 correctly emit empty 158-byte envelopes. B0 short and B1 both include irrelevant m000/distractors; B0 long overflows. No absent requirement is invented. |
| absent / test | unobserved encryption/AES256 is absent from all visible records; every policy has 0/1 recall on both. This is an unanswerable workload, not a retrieval defect. B0 short and B1 select only irrelevant observations; B2/B3 abstain. B0 long also overflows. |
| crowded / test | m000 matches “cache” but ranks 9 short and 81 long. Short: B2 packs d000; B3's 553-byte omissions-only payload leaves m000 out. Long: cap 50 excludes m000 for both; B2 returns d000, B3 overflows at 2357 bytes. B0 overflows both; B1 chooses newest distractor. Cap/ranking exclusion and packing/metadata losses are distinct and can coexist. |
| unresolved / test | B2/B3 retain both global-mutex requirement and prohibition, m000/m001, in both. B0/B1 short preserve both plus distractors; long loses both by overflow/recency. No automatic contradiction resolution is performed. |

The preregistered loss classifier gives overflow precedence over candidate-cap classification. Consequently B3 crowded-80 is labeled required_overflow while its saved lexical rank 81 also establishes exclusion by the 50-candidate cap. The report preserves both observations rather than changing classifier rules after evaluation. There is no standalone unexplained ranking miss within the cap: the observed within-cap required loss is crowded-8 packing; the beyond-cap match is crowded-80. These stages are diagnostics, not estimates of how a different policy would perform.

### Negative findings and uncertainty

B3 shows no recall advantage over B2 in this workload. Native omission metadata can consume the entire budget even without caller pins. Zero offered stale/superseded/foreign records does not imply safe behavior on every adversarial store. Missing-source recall is irreducibly zero without external evidence; low lexical overlap is not repaired by larger unused byte capacity in these observed outputs. Full history and recency become weak at this workload's deliberately early evidence and long distractor horizons; this construction limits generalization.

Nine synthetic held-out families are a small, inspectable, hand-authored sample. Two horizons, two timing repetitions and two whole-run reproductions are not additional independent families. Source and oracle authors can share mistakes; lexical duplicate validation cannot establish semantic independence. No random population sampling, success floor, task execution oracle, economic model, power analysis or confirmatory hypothesis test exists here. No strong statistical significance, generalization or scientific superiority claim follows. No source citation was added and prior-art claims remain unverified.

## Local latency and cache conditions

Exact nanosecond observations from both runs are below; medians can be half-integers. Each sample includes the frozen baseline adapter, serialization and B2/B3 match-count instrumentation, excluding fixture setup, scorer, recovery worker and new post-selection ranking diagnostic. Samples include applicable overflow calls. Inapplicable checks are exported but excluded from these summaries. Repeated calls share warm/uncontrolled SQLite/OS caches; no cold-cache control, provider prompt cache or KV-cache measurement was made. These are instrumented local observations, not isolated engine speed claims.

| Run | Baseline | Applicable samples | Median ns | Nearest-rank p95 ns |
| --- | --- | --- | --- | --- |
| run-1 | B0 | 60 | 540604.5 | 1048958 |
| run-1 | B1 | 60 | 738333.5 | 2607709 |
| run-1 | B2 | 60 | 110417.0 | 610583 |
| run-1 | B3 | 64 | 93667.0 | 398834 |
| run-2 | B0 | 60 | 579937.5 | 1019875 |
| run-2 | B1 | 60 | 741791.5 | 2568083 |
| run-2 | B2 | 60 | 108020.5 | 623167 |
| run-2 | B3 | 64 | 94333.0 | 402375 |

## Reproducibility and artifacts

Both runs recorded Python 3.14.5, SQLite 3.53.4, macOS-27.0.1-arm64-arm-64bit-Mach-O, arm64, 10 logical CPUs, Git revision `985df27b0744d68954b4ac54bdb3ae01dc59f12f`, git_dirty=false, worktree hash `fae05634b291c520ae5df189bc08c9210140ed6277a26787e48f75a905e048f9`. SQLite FTS5 was exercised by the offline regression suite and campaign retrieval. Other Python/SQLite/OS versions, physical RAM, power-loss behavior and hardware-independent performance were not verified in P2B.

Both independent CLI processes emitted 128 rows and 256 timing samples; all 122 applicable pair outcomes were stable across their two repetitions. Across runs, results.json, analysis.json and metrics.csv are byte-identical. Two further verify CLI processes independently rescored all predictions without executing a baseline, checked all derived artifacts, timing coverage and completion file hashes. Both returned files_verified=5, independent_rescore=true, rows=128, timing_samples=256 and this canonical result hash:

```text
4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359
```

This internal hash excludes its own field; raw-file hashes below include the hash field and trailing newline. Timing observations and timing-bearing SUMMARY.md intentionally differ between runs. All files are kept under ignored `.local/p2b-20261122`, separate from earlier artifacts, without overwrite. Full synthetic payloads are included only in these explicitly requested local research outputs, not default runtime logs.

| Artifact | Run 1 SHA-256 | Run 2 SHA-256 |
| --- | --- | --- |
| SUMMARY.md | `123f978c498c174e91398688b9380ab840988600394955746862c86b67b05363` | `4446407a2d54ef8636a3c3f35f6225ea7a7666036db051373c48cce5946a91bf` |
| analysis.json | `ca4424ae895fa8bc92f833710ccca6868365af0e4e15bac10de110ce7dd33af7` | `ca4424ae895fa8bc92f833710ccca6868365af0e4e15bac10de110ce7dd33af7` |
| metrics.csv | `4d5475f0a8919c60a8518409de63b95df7363562ca1c0741fa1fae9eef9f273b` | `4d5475f0a8919c60a8518409de63b95df7363562ca1c0741fa1fae9eef9f273b` |
| observations.json | `6ab2e82cccf79ef205f41a7204a0b4f3a7e75de9870f2255bb18870e6bd713d6` | `c0bf6f1b5735caed4edad03f297b9deb9ac3ada660c5278d69750b1dd81d492b` |
| results.json | `81d2b16c2659deb203432d82a26c476739d7b3fcb791ae5c188d84624f10171f` | `81d2b16c2659deb203432d82a26c476739d7b3fcb791ae5c188d84624f10171f` |
| complete.json | `c53200bea0c3729dd7c4a8f484e81ce48e374a9d522579bead889400abdc587f` | `258f44998987cda285a867a97039b2692b1cb1c75878f59cfe8baf567d775baa` |

Identical deterministic file sizes: results.json 348488 bytes; analysis.json 320882; metrics.csv 75418. Each run's five emitted files are covered by complete.json. Hashes detect accidental modification, not malicious joint rewriting. Rescoring validates evidence fidelity and metadata, not proof that a hostile producer executed the declared policy. Diagnostic rank lists are checked against live retrieval during execution and reproduced in the second run; rescore checks their eligible membership/counts, not a fresh database reconstruction of ranking. No hostile-code or OS-wide network sandbox is claimed.

## Exact execution and verification commands

From the repository root; all campaign/audit/verify commands exited 0:

```sh
git status --short --branch
git rev-parse HEAD
PYTHONPATH=src python3 tests/run_offline.py > .local/p2b-baseline-tests.log 2>&1
# Baseline commit after the 159-test check and P2A structural check:
git add AGENTS.md README.md docs/BENCHMARK_PROTOCOL.md docs/IMPLEMENTATION_ROADMAP.md docs/REQUIREMENTS.md benchmarks/protocol.json docs/P2A_BASELINES.md docs/P2A_BENCHMARK_SPEC.md docs/P2A_ORACLE_AND_METRICS.md docs/P2A_REPORT.md src/episodic_bench tests/test_benchmark.py && git commit -m "Freeze P2A offline benchmark harness and baselines"
# Extension tests, before any held-out policy execution:
PYTHONPATH=src python3 tests/run_offline.py > .local/p2b-extension-tests-2.log 2>&1
python3 -m compileall -q src tests
git diff --check
PYTHONPATH=src python3 -m episodic_bench.campaign audit --manifest .local/p2a-20261121/manifest.json
git add AGENTS.md README.md docs/IMPLEMENTATION_ROADMAP.md benchmarks/p2b_campaign.json docs/P2B_CAMPAIGN.md src/episodic_bench/campaign.py src/episodic_bench/campaign_analysis.py tests/test_campaign.py && git commit -m "Register fixed P2B campaign and descriptive analysis before evaluation"
git rev-parse HEAD
git status --porcelain
mkdir -p .local/p2b-20261122
PYTHONPATH=src python3 -m episodic_bench.campaign audit --manifest .local/p2a-20261121/manifest.json
PYTHONPATH=src python3 -m episodic_bench.campaign run --manifest .local/p2a-20261121/manifest.json --out .local/p2b-20261122/run-1
PYTHONPATH=src python3 -m episodic_bench.campaign run --manifest .local/p2a-20261121/manifest.json --out .local/p2b-20261122/run-2
PYTHONPATH=src python3 -m episodic_bench.campaign verify --manifest .local/p2a-20261121/manifest.json --out .local/p2b-20261122/run-1
PYTHONPATH=src python3 -m episodic_bench.campaign verify --manifest .local/p2a-20261121/manifest.json --out .local/p2b-20261122/run-2
PYTHONPATH=src python3 tests/run_offline.py > .local/p2b-final-tests.log 2>&1
```

Pre-execution extension result: `Ran 172 tests in 5.725s; OK; Network audit attempts: 0`. Post-campaign regression: `Ran 172 tests in 4.564s; OK; Network audit attempts: 0`. Both had **172 passed, 0 failed, 0 errors, 0 skips**. Original tests: 39 P1A + 36 P1B + 26 P1C + 32 P1D + 26 P2A = 159; new F01Campaign = 13.

The first extension-development run had one failing new assertion: it expected a B2 recall denominator of 34 rather than 32, forgetting the two inapplicable pinned cases. Corrected only that new assertion before registration and held-out execution. No original assertion or scorer changed. Its log is `.local/p2b-extension-tests-1.log` (172 tests, one failure, zero network attempts). The command wrapper also attempted to assign zsh's read-only `status` variable; later commands used `p2b_test_exit` and propagated the actual suite exit. These development failures are not hidden as passing checks.

| P2B gate | Automated/observed evidence |
| --- | --- |
| Frozen baseline and guard | F01 parent byte-comparison, registration counts, changed-registration rejection; unchanged E01/E04 and full audit. |
| Complete execution | Both CLI runs: 128 rows, 122 applicable + 6 inapplicable, 256 observations; F01 missing/duplicate/malformed/applicability/candidate-metadata rejection. |
| Scoring integrity | F01 rescore-never-executes, altered score/byte/baseline/case rejection; unchanged E03 exact oracle mutation tests. |
| Applicability and paired analysis | F01 common-subset/paired/undefined checks; all 30 common cases and nine paired held-out families exported. |
| Failure attribution | F01 synthetic lexical/cap/packing/overflow/unavailable checks; actual per-case appendix and saved diagnostics. |
| Timing | F01 coverage, duplicate/negative/bool/binding rejection and median/p95 checks; separate variable observations. |
| Persistence/reproduction | F01 dev fresh-process recovery/determinism/ranking checks; unchanged D01–D05 crash/recovery regressions; two independent full campaign processes. |
| Artifacts | F01 export/verification/no-overwrite/tamper/rehashed-derived-artifact/completion-path tests; both complete manifests verified. |
| Offline limits | Socket-denied suite and campaign/recovery CLIs; zero suite network attempts. No package installation, model/paid calls or deployment. |

## Gate and next-stage recommendation

**PASSED / READY for separately authorized next-stage research planning.** No required P2B verification failure remains. Do not interpret this as readiness for model-based agents, a release, or paid evaluation. The research objective—total inference and memory cost per successful coding task—remains unmeasured.

The next proposal should preregister genuinely independent workload families and a task-success oracle, define the acceptable success floor and economic accounting, and decide how native metadata overhead and unanswerable tasks should be studied without redefining these frozen results. The observed lexical, candidate-cap and omission-budget failures are questions to investigate under a new approved protocol, not permission to tune this held-out set. Preserve the current dataset and outputs as historical evidence. No improved policy, new workload, agent integration or paid experiment was begun.

## Final structural and preservation checks

The pre-execution extension structural check passed 68 text files, 145 local links and 172 test methods. After report completion, the following commands were executed. These include untracked report files, which `git diff --check` alone does not inspect. The narrow credential scan is not a universal secret detector.

```sh
python3 - <<'PY'
import ast
from pathlib import Path
import re
import subprocess
files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],text=True).splitlines()
links=0
for name in files:
    p=Path(name)
    s=p.read_text(encoding='utf-8')
    assert not s or s.endswith('\n'),name
    assert all(line==line.rstrip() for line in s.splitlines()),name
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}',s),name
    if p.suffix=='.md':
        assert len(re.findall(r'^```',s,re.M))%2==0,name
        for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)',s):
            if '://' not in target:
                assert (p.parent/target.split('#')[0]).is_file(),(name,target)
                links+=1
methods=sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_')
            for p in Path('tests').glob('test_*.py') for n in ast.walk(ast.parse(p.read_text())))
assert methods==172,methods
assert not list(Path('.').glob('.p*a-test-*'))
subprocess.run(['git','diff','--check'],check=True)
print(f'PASS: {len(files)} text files; {links} local links; {methods} test methods; whitespace/fences/narrow secret scan; no temporary test directories')
PY
PYTHONPATH=src python3 - <<'PY'
from pathlib import Path
from hashlib import sha256
from episodic_bench.runner import load, verify_freeze
from episodic_bench.campaign import audit, verify
m=load('.local/p2a-20261121/manifest.json')
print('Parent:',verify_freeze(m))
print('Campaign:',audit(m)['hash'])
p=Path('.local/p2b-20261122')
for name in ('results.json','analysis.json','metrics.csv'):
    first=(p/'run-1'/name).read_bytes()
    assert first==(p/'run-2'/name).read_bytes(),name
    print(name,'identical',len(first),'bytes',sha256(first).hexdigest())
for run in ('run-1','run-2'):
    print(run,verify(p/run,m))
PY
python3 -m compileall -q src tests
git diff --check
git status --short
```

Observed final structural result: **PASS: 70 text files; 157 local links; 172 test methods; whitespace/fences/narrow secret scan; no temporary test directories**. Both frozen locks and both completion manifests reverified; all three deterministic exports again matched byte-for-byte. Compilation and whitespace checks exited 0. Campaign code/registration are committed; final README/roadmap updates and the two reporting documents remain uncommitted. Local result artifacts are ignored and no commit was pushed.
