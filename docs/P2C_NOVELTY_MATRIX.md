# P2C capability, novelty and failure matrix

Assessment date: 2026-11-22. Basis: actual source, P1A–P2B reports, independently verified P2B artifacts and the [primary-source register](P2C_PRIOR_ART.md). **No scientific novelty is established.** A useful independent implementation and a scientific contribution are different claims.

## Capability-to-prior-art matrix

Categories: **E** standard engineering; **R** established research method reproduced in simplified form (not a reproduction of a named paper's results); **M** missing/partial capability; **C** candidate contribution requiring new evidence; **U** unsupported claim.

| Capability / category | Actual repository evidence | Closest precedent | Assessment / missing evidence |
| --- | --- | --- | --- |
| Local transactional event history, idempotency, scoped ownership — E | Store, schema 1, A01–A08; exact source hashes and sequences. | SQLite transactions; R19; persistence concepts R05. | Useful engineering; not a new memory-selection method or authenticated truth. |
| Typed, source-linked records — E/R | RecordStore, schema 2, B01/B04; caller supplies text, state, polarity, supersession. | Fact/note memory R03/R06; temporal memory R04. | No extraction, entailment or automatic contradiction resolution. Source reference is not proof of support. |
| Query-conditioned lexical retrieval — R | `_literal_query`, `_retrieve_snapshot`: literal AND, BM25, BINARY ties; eligibility before LIMIT 50. | R07/R17/R19. | Standard lexical ranking; no learned utility estimate, semantic matching or reranker. |
| Current-state filtering — E/R | Explicit active/current-or-durable fingerprints and one-to-one supersession. | R04/R07/R09. | Narrow explicit validity, not temporal inference or automatic identification of current truth. |
| Bounded exact context and caller pins — E/R | ContextAssembler/current-v1, exact UTF-8 envelope, mandatory-first then frozen lexical order. | Context management R01/R02; bounded context gathering R08. | Does not infer criticality. P2B ordinary required IDs are hidden, not supplied as pins. |
| Durable checkpoints/restart — E | CheckpointStore, schema 3, D01–D05; generation guards, reference validation, replay pages. | R05. | Tested process recovery, no filesystem rollback, external exactly-once guarantee or scientific novelty. |
| Offline exact benchmark and frozen artifacts — E/R | P2A validator/scorer; P2B scope extension, independent rescore and completion hashes. | Executable evaluation R09/R18; memory protocols R07/R08/R10. | Valuable research infrastructure, but only 32 synthetic memory cases and no coding action outcomes. |
| Semantic/hybrid retrieval and reranking — M | Absent from production and baselines. | R04/R17. | Must compare established alternatives before crediting a new selector. No embedding service authorized. |
| Automatic formation, consolidation or forgetting — M | Caller records are retained; no learned writer, compactor or retention policy. | R03/R06/R11/R14/R15. | Research motivation is broader than implementation. DB growth is not capped by context budgets. |
| Failure-driven or consequence-sensitive exposure — M/C | No risk/utility estimator; B3 shares B2 lexical ranking. | R10/R11/R13/R16. | Candidate is only a narrowly constrained, testable variation; broad mechanism names are not novel. |
| Utility prediction without privileged answers — C | Not implemented; no evidence that allowed metadata predicts downstream harm. | R10 measures utility; R11/R13 address feedback-conditioned behavior. | Potential study: incremental value over simple explicit constraints under a fixed local budget. Need deployment-time features and new families. |
| Full cost per successful coding task — M/C | P2B reports bytes/adapter timings; agent_task_success NOT_MEASURED. | Strong direct evaluation overlap R09/R10/R14; coding task overlap R11/R12/R18. | Potential application-specific evidence, not a new economic objective. Formation, retries, model usage and actual task outcomes are absent. |
| Scientific superiority, universal safety, minimum task success, novel algorithm — U | 172 tests and deterministic campaigns cannot establish these. | None needed to reject unsupported inference. | Do not claim. No published system was run against ours. |

The existing storage and benchmark layers are suitable infrastructure for experiments. They do not justify renaming current-v1 as a novel “consequence-aware” algorithm. Categories R and C are not assertions of original contribution. The current candidate distinction is an information-and-resource restriction: can *cheap, selection-time-available signals* improve preservation of future-task-critical requirements beyond simple typed notes? Whether that restriction is useful or original remains unproven.

## Frozen P2B evidence and interpretation

Frozen result hash: `4eaed21a76c473a338421b994ec96882420c378e5e76b14f97a0cb6f162e3359`. The [full report](P2B_REPORT.md) and [128-row appendix](P2B_CASE_RESULTS.md) remain unchanged. Classification is an interpretation, not a retuned score or claim that a proposed remedy was tested.

A = established approaches address the narrow mechanism, **not** proof that an alternative would solve these cases under equal budgets. B = known unresolved trade-off. C = potentially open only under a narrower information/resource setting. D = implementation-specific behavior. Multiple labels may apply; primary label is first.

| Observation with exact evidence | Class | Established explanation / alternatives | Research implication |
| --- | --- | --- | --- |
| B2=B3 required recall 24/32 on 30 common-applicable cases; macro 5/7. Both held-out recalls 12/20; macro 1/2. | D | Same P1B lexical candidate ranking, different native packing; no new retrieval algorithm in B3. | Equality on this set is not statistical equivalence or evidence that all selectors are exhausted. |
| lexical_gap: both lexical arms miss m000 in both horizons; query has zero eligible matches; 158/4096-byte empty envelopes. | A, B | Semantic/hybrid search and query expansion are established alternatives (R07/R17); exact literal AND cannot bridge vocabulary mismatch. | Not an original problem. Equal-budget benefit and reliable negation handling still need evaluation. |
| lexical_trap: required m000 is not a literal match; high-overlap irrelevant records are returned. Long B2 selects 13 distractors, B3 7. | A, B | Learned reranking/semantic signals can improve relevance, but reranking only these lexical candidates cannot recover missing m000. | Separate candidate generation from ranking and reader distraction. No guaranteed fix inferred. |
| crowded-80: m000 lexical rank 81, cap 50; 31/81 eligible matches excluded. | B, D | Finite candidate work versus recall is familiar; wider/adaptive pools or alternate candidate generators are alternatives. | A hard cap is an implementation choice; removing it is not a new algorithm and cannot be free in cost comparisons. |
| crowded-8: m000 rank 9 enters candidates but is not packed. B2 returns d000; B3 emits 553 bytes of omissions without records. | B, D | Ranked greedy packing and metadata allocation compete for finite context. | Separate within-pool packing from retrieval. A later representation ablation needs a new version and authorization. |
| crowded-80: B3 raises required_overflow with no pins, required_bytes=2357, budget=600. | D | The assembler first serializes all optional omissions; that envelope alone exceeds budget. | Engineering/serialization behavior, not evidence for a novel semantic-memory problem. Do not silently change frozen behavior. |
| B0 long-history overflow; B1 discards earlier useful evidence. All-common recall each 13/32; B0 overflows 17/30, B1 0/30. | B, A | Finite context, recency bias and relevance selection are established trade-offs (R01/R07/R18). | P2B deliberately places evidence early; realistic task distributions and strong baselines are required. |
| absent: required unobserved missing from source, 0/1 per case for every baseline. | B | No selector can faithfully recover an unobserved source fact. Abstention or explicitly authorized source acquisition changes the task. | Preserve denominator and separate unanswerable tasks. Do not train a selector to invent the label. |
| No observed offered stale/superseded/foreign records; opposing constraints retained by B2/B3, contradiction coverage 4/4. | E; possible C for future action use | Explicit state filters and exact copying work on these cases. Semantic validity and acting on conflicting evidence remain separate. | No evidence that a real coding agent obeys a returned constraint. The only narrow open question is downstream utility under realistic restrictions. |
| Shared fresh-process recovery 2/2 per baseline, within-run stability 122/122 applicable pairs. | E | Checkpoint correctness and deterministic execution, not retrieval superiority. | Keep engineering guarantees separate from success/cost hypotheses. |

No P2B failure is, by itself, category C evidence of originality. The potential narrow question arises from the *joint* constraint of deployment-visible features, low local overhead and independently executable coding outcomes. It needs a new protocol and could be defeated by an ordinary notebook, source reread or stronger existing retrieval.

## Claims boundary and documentation review

The uncommitted P2B report correctly separates common applicability, held-out paired families, undefined metrics, omission overhead and agent task success. Reverification agrees with its stored observations. Historical documents retain phase-specific stop/status statements: for example REQUIREMENTS still says P2B was unauthorized at the P2A snapshot, while the later report records its authorization/execution. These are chronology issues, not current authorization restrictions; P2C's user instruction is current authority. No historical or frozen document was edited to conceal this.

Known interpretation limits: global FTS statistics can reflect foreign/history records; process-kill tests do not prove power-loss durability; fingerprints are caller assertions; optional omissions describe capped candidates only; hashes are not authentication. None is upgraded to a stronger claim in this assessment.
