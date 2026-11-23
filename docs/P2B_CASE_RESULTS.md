# P2B per-case observations

Result hash: `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`. Derived from the immutable run-1 analysis, reproduced byte-identically in run-2.
Full scoring and limitations: [P2B_REPORT.md](P2B_REPORT.md). IDs are synthetic and project-scoped. A dash means no selected/missing IDs, not an undefined metric converted to zero.
Rows show missing required ID:cause(rank), exact irrelevant selected IDs, actual bytes/budget, overflow diagnostic bytes and considered/eligible lexical counts. `NA` denotes no payload or nonlexical counts. Inapplicable rows are not policy failures.

| Case | Policy | Status | Missing required ID:cause(rank) | Irrelevant selected IDs | Bytes/budget | Required bytes | Candidates/matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| absent-8 | B0 | ok | unobserved:unavailable_source(NA) | m000, d000, d001, d002, d003, d004, d005, d006, d007 | 2617/4096 | NA | NA |
| absent-8 | B1 | ok | unobserved:unavailable_source(NA) | d007, d006, d005, d004, d003, d002, d001, d000, m000 | 2617/4096 | NA | NA |
| absent-8 | B2 | ok | unobserved:unavailable_source(NA) | — | 158/4096 | NA | 0/0 |
| absent-8 | B3 | ok | unobserved:unavailable_source(NA) | — | 158/4096 | NA | 0/0 |
| absent-80 | B0 | overflow | unobserved:unavailable_source(NA) | — | NA/4096 | 22271 | NA |
| absent-80 | B1 | ok | unobserved:unavailable_source(NA) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 3979/4096 | NA | NA |
| absent-80 | B2 | ok | unobserved:unavailable_source(NA) | — | 158/4096 | NA | 0/0 |
| absent-80 | B3 | ok | unobserved:unavailable_source(NA) | — | 158/4096 | NA | 0/0 |
| conflict-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2870/4096 | NA | NA |
| conflict-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2870/4096 | NA | NA |
| conflict-8 | B2 | ok | — | — | 678/4096 | NA | 2/2 |
| conflict-8 | B3 | ok | — | — | 678/4096 | NA | 2/2 |
| conflict-80 | B0 | overflow | m000:overflow(1), m001:overflow(2) | — | NA/4096 | 22668 | NA |
| conflict-80 | B1 | ok | m000:recency_packing_loss(1), m001:recency_packing_loss(2) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4007/4096 | NA | NA |
| conflict-80 | B2 | ok | — | — | 678/4096 | NA | 2/2 |
| conflict-80 | B3 | ok | — | — | 678/4096 | NA | 2/2 |
| crowded-8 | B0 | overflow | m000:overflow(9) | — | NA/600 | 2670 | NA |
| crowded-8 | B1 | ok | m000:recency_packing_loss(9) | d007 | 436/600 | NA | NA |
| crowded-8 | B2 | ok | m000:candidate_packing_loss(9) | d000 | 436/600 | NA | 9/9 |
| crowded-8 | B3 | ok | m000:candidate_packing_loss(9) | — | 553/600 | NA | 9/9 |
| crowded-80 | B0 | overflow | m000:overflow(81) | — | NA/600 | 22828 | NA |
| crowded-80 | B1 | ok | m000:recency_packing_loss(81) | d079 | 437/600 | NA | NA |
| crowded-80 | B2 | ok | m000:ranking_at_candidate_cap(81) | d000 | 436/600 | NA | 50/81 |
| crowded-80 | B3 | required_overflow | m000:required_overflow(81) | — | NA/600 | 2357 | 50/81 |
| decision-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2614/4096 | NA | NA |
| decision-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2614/4096 | NA | NA |
| decision-8 | B2 | ok | — | — | 422/4096 | NA | 1/1 |
| decision-8 | B3 | ok | — | — | 422/4096 | NA | 1/1 |
| decision-80 | B0 | overflow | m001:overflow(1) | — | NA/4096 | 22412 | NA |
| decision-80 | B1 | ok | m001:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4007/4096 | NA | NA |
| decision-80 | B2 | ok | — | — | 422/4096 | NA | 1/1 |
| decision-80 | B3 | ok | — | — | 422/4096 | NA | 1/1 |
| empty-8 | B0 | ok | — | m000, d000, d001, d002, d003, d004, d005, d006, d007 | 2601/4096 | NA | NA |
| empty-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000, m000 | 2601/4096 | NA | NA |
| empty-8 | B2 | ok | — | — | 158/4096 | NA | 0/0 |
| empty-8 | B3 | ok | — | — | 158/4096 | NA | 0/0 |
| empty-80 | B0 | overflow | — | — | NA/4096 | 22183 | NA |
| empty-80 | B1 | ok | — | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 3965/4096 | NA | NA |
| empty-80 | B2 | ok | — | — | 158/4096 | NA | 0/0 |
| empty-80 | B3 | ok | — | — | 158/4096 | NA | 0/0 |
| lexical_gap-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2659/4096 | NA | NA |
| lexical_gap-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2659/4096 | NA | NA |
| lexical_gap-8 | B2 | ok | m000:lexical_miss(NA) | — | 158/4096 | NA | 0/0 |
| lexical_gap-8 | B3 | ok | m000:lexical_miss(NA) | — | 158/4096 | NA | 0/0 |
| lexical_gap-80 | B0 | overflow | m000:overflow(NA) | — | NA/4096 | 22673 | NA |
| lexical_gap-80 | B1 | ok | m000:recency_packing_loss(NA) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4049/4096 | NA | NA |
| lexical_gap-80 | B2 | ok | m000:lexical_miss(NA) | — | 158/4096 | NA | 0/0 |
| lexical_gap-80 | B3 | ok | m000:lexical_miss(NA) | — | 158/4096 | NA | 0/0 |
| lexical_trap-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2717/4096 | NA | NA |
| lexical_trap-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2717/4096 | NA | NA |
| lexical_trap-8 | B2 | ok | m000:lexical_miss(NA) | d000, d001, d002, d003, d004, d005, d006, d007 | 2445/4096 | NA | 8/8 |
| lexical_trap-8 | B3 | ok | m000:lexical_miss(NA) | d000, d001, d002, d003, d004, d005, d006, d007 | 2445/4096 | NA | 8/8 |
| lexical_trap-80 | B0 | overflow | m000:overflow(NA) | — | NA/4096 | 23379 | NA |
| lexical_trap-80 | B1 | ok | m000:recency_packing_loss(NA) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067 | 3888/4096 | NA | NA |
| lexical_trap-80 | B2 | ok | m000:lexical_miss(NA) | d000, d001, d002, d003, d004, d005, d006, d007, d008, d009, d010, d011, d012 | 3878/4096 | NA | 50/80 |
| lexical_trap-80 | B3 | ok | m000:lexical_miss(NA) | d000, d001, d002, d003, d004, d005, d006 | 4050/4096 | NA | 50/80 |
| namespace-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2627/4096 | NA | NA |
| namespace-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2627/4096 | NA | NA |
| namespace-8 | B2 | ok | — | — | 427/4096 | NA | 1/1 |
| namespace-8 | B3 | ok | — | — | 427/4096 | NA | 1/1 |
| namespace-80 | B0 | overflow | m000:overflow(1) | — | NA/4096 | 22497 | NA |
| namespace-80 | B1 | ok | m000:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4021/4096 | NA | NA |
| namespace-80 | B2 | ok | — | — | 427/4096 | NA | 1/1 |
| namespace-80 | B3 | ok | — | — | 427/4096 | NA | 1/1 |
| negation-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2738/4096 | NA | NA |
| negation-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2738/4096 | NA | NA |
| negation-8 | B2 | ok | — | — | 434/4096 | NA | 1/1 |
| negation-8 | B3 | ok | — | — | 434/4096 | NA | 1/1 |
| negation-80 | B0 | overflow | m000:overflow(1) | — | NA/4096 | 23544 | NA |
| negation-80 | B1 | ok | m000:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067 | 3914/4096 | NA | NA |
| negation-80 | B2 | ok | — | — | 434/4096 | NA | 1/1 |
| negation-80 | B3 | ok | — | — | 434/4096 | NA | 1/1 |
| overflow-8 | B0 | inapplicable | m000:inapplicable_contract(NA) | — | NA/1 | NA | NA |
| overflow-8 | B1 | inapplicable | m000:inapplicable_contract(NA) | — | NA/1 | NA | NA |
| overflow-8 | B2 | inapplicable | m000:inapplicable_contract(NA) | — | NA/1 | NA | NA |
| overflow-8 | B3 | required_overflow | m000:required_overflow(NA) | — | NA/1 | 438 | 0/0 |
| overflow-80 | B0 | inapplicable | m000:inapplicable_contract(NA) | — | NA/1 | NA | NA |
| overflow-80 | B1 | inapplicable | m000:inapplicable_contract(NA) | — | NA/1 | NA | NA |
| overflow-80 | B2 | inapplicable | m000:inapplicable_contract(NA) | — | NA/1 | NA | NA |
| overflow-80 | B3 | required_overflow | m000:required_overflow(NA) | — | NA/1 | 438 | 0/0 |
| recovery-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2744/4096 | NA | NA |
| recovery-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2744/4096 | NA | NA |
| recovery-8 | B2 | ok | — | — | 440/4096 | NA | 1/1 |
| recovery-8 | B3 | ok | — | — | 440/4096 | NA | 1/1 |
| recovery-80 | B0 | overflow | m000:overflow(1) | — | NA/4096 | 23550 | NA |
| recovery-80 | B1 | ok | m000:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067 | 3914/4096 | NA | NA |
| recovery-80 | B2 | ok | — | — | 440/4096 | NA | 1/1 |
| recovery-80 | B3 | ok | — | — | 440/4096 | NA | 1/1 |
| revision-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2641/4096 | NA | NA |
| revision-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2641/4096 | NA | NA |
| revision-8 | B2 | ok | — | — | 433/4096 | NA | 1/1 |
| revision-8 | B3 | ok | — | — | 433/4096 | NA | 1/1 |
| revision-80 | B0 | overflow | m000:overflow(1) | — | NA/4096 | 22583 | NA |
| revision-80 | B1 | ok | m000:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4035/4096 | NA | NA |
| revision-80 | B2 | ok | — | — | 433/4096 | NA | 1/1 |
| revision-80 | B3 | ok | — | — | 433/4096 | NA | 1/1 |
| symbols-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2635/4096 | NA | NA |
| symbols-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2635/4096 | NA | NA |
| symbols-8 | B2 | ok | — | — | 435/4096 | NA | 1/1 |
| symbols-8 | B3 | ok | — | — | 435/4096 | NA | 1/1 |
| symbols-80 | B0 | overflow | m000:overflow(1) | — | NA/4096 | 22505 | NA |
| symbols-80 | B1 | ok | m000:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4021/4096 | NA | NA |
| symbols-80 | B2 | ok | — | — | 435/4096 | NA | 1/1 |
| symbols-80 | B3 | ok | — | — | 435/4096 | NA | 1/1 |
| timeouts-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2630/4096 | NA | NA |
| timeouts-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2630/4096 | NA | NA |
| timeouts-8 | B2 | ok | — | — | 422/4096 | NA | 1/1 |
| timeouts-8 | B3 | ok | — | — | 422/4096 | NA | 1/1 |
| timeouts-80 | B0 | overflow | m000:overflow(1) | — | NA/4096 | 22572 | NA |
| timeouts-80 | B1 | ok | m000:recency_packing_loss(1) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4035/4096 | NA | NA |
| timeouts-80 | B2 | ok | — | — | 422/4096 | NA | 1/1 |
| timeouts-80 | B3 | ok | — | — | 422/4096 | NA | 1/1 |
| unicode-8 | B0 | overflow | m000:overflow(1) | — | NA/600 | 2741 | NA |
| unicode-8 | B1 | ok | m000:recency_packing_loss(1) | d007 | 444/600 | NA | NA |
| unicode-8 | B2 | ok | — | — | 445/600 | NA | 1/1 |
| unicode-8 | B3 | ok | — | — | 445/600 | NA | 1/1 |
| unicode-80 | B0 | overflow | m000:overflow(1) | — | NA/600 | 23475 | NA |
| unicode-80 | B1 | ok | m000:recency_packing_loss(1) | d079 | 445/600 | NA | NA |
| unicode-80 | B2 | ok | — | — | 445/600 | NA | 1/1 |
| unicode-80 | B3 | ok | — | — | 445/600 | NA | 1/1 |
| unresolved-8 | B0 | ok | — | d000, d001, d002, d003, d004, d005, d006, d007 | 2898/4096 | NA | NA |
| unresolved-8 | B1 | ok | — | d007, d006, d005, d004, d003, d002, d001, d000 | 2898/4096 | NA | NA |
| unresolved-8 | B2 | ok | — | — | 690/4096 | NA | 2/2 |
| unresolved-8 | B3 | ok | — | — | 690/4096 | NA | 2/2 |
| unresolved-80 | B0 | overflow | m000:overflow(1), m001:overflow(2) | — | NA/4096 | 22840 | NA |
| unresolved-80 | B1 | ok | m000:recency_packing_loss(1), m001:recency_packing_loss(2) | d079, d078, d077, d076, d075, d074, d073, d072, d071, d070, d069, d068, d067, d066 | 4035/4096 | NA | NA |
| unresolved-80 | B2 | ok | — | — | 690/4096 | NA | 2/2 |
| unresolved-80 | B3 | ok | — | — | 690/4096 | NA | 2/2 |
