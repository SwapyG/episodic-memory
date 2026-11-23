# P2C primary-literature review

Reviewed 2026-11-22. This is a bounded literature assessment, not a systematic-review completeness claim. Public primary pages were accessed; no external system was installed or executed. **Verified means the source was inspected, not that its results were reproduced.** Confidence separates mechanism overlap from empirical transfer. Historical [PRIOR_ART.md](PRIOR_ART.md) remains unchanged and explicitly unverified as a record of the earlier phase.

Searches covered the requested titles plus episodic memory, coding-agent experience reuse, consolidation/forgetting, task utility, temporal updates, checkpointing, hybrid retrieval/reranking, context allocation and cost-aware executable evaluation. Secondary search results were discovery leads only. Primary abstracts, methods/evaluation sections, official documentation and the Graphiti original repository were used below. Papers' numerical comparisons are not interchangeable: tasks, readers, oracles, prompts, budgets and accounting differ. None establishes that this repository improves task success.

## Evidence register

Each entry records bibliographic identity/status, question/mechanism, comparisons/oracles/metrics, limitations and overlap. “Not verified” is explicit where the reviewed material did not establish a detail. Dates are those displayed by the linked primary source, not guessed from identifiers. Documentation has access dates rather than invented publication dates. Full author lists are provided for papers.

### R01 — MemGPT

Charles Packer, Sarah Wooders, Kevin Lin, Vivian Fang, Shishir G. Patil, Ion Stoica, Joseph E. Gonzalez. *MemGPT: Towards LLMs as Operating Systems*. arXiv:2310.08560, 2023-10-12; inspected v2, 2024-02-12. Preprint; venue not verified. [Bibliography](https://arxiv.org/abs/2310.08560), [paper](https://arxiv.org/html/2310.08560v2).

Question/mechanism: extending finite context through model-controlled memory tiers, paging and control-flow interrupts. Comparisons include fixed-context models and retrieval/document baselines; evaluation covers multi-session conversation and document tasks, including deep-memory retrieval and nested key-value lookup. Metrics include answer correctness and conversational consistency/engagement assessments; not a general executable coding-success oracle. Limitations: model/tool-call overhead, chosen contexts/tasks, and no transfer of published scores to this runtime. Overlap: external persistent memory, context allocation and continuity. Our runtime does not implement autonomous paging or an agent controller. Confidence: high on architectural overlap; low on comparative economics without reproduction.

### R02 — Letta, current documentation

Letta maintainers. *Memory*, Agent SDK documentation, undated living documentation, accessed 2026-11-22. [Official documentation](https://docs.letta.com/agent-sdk/memory).

Question/mechanism: persistent agent memory exposed through files, with system memory included in context and other files available on demand. This is current product documentation, not the historical MemGPT experimental configuration. The old `/concepts/memgpt/` URL redirected to legacy SDK documentation during review. Baselines, experimental oracle and quantitative metrics: not specified by this page. Limitations: mutable documentation, deployment-specific behavior and no pinned implementation reproduction. Overlap: persistent external state and selective exposure; not evidence for our proposed loss-sensitive selector. Confidence: high for documented concepts, medium for version-specific comparison. Hosted/shared-memory features are not dependencies approved for this project.

### R03 — Mem0

Prateek Chhikara, Dev Khant, Saket Aryan, Taranjeet Singh, Deshraj Yadav. *Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory*. arXiv:2504.19413v1, 2025-04-28; preprint, venue not verified. [Bibliography](https://arxiv.org/abs/2504.19413), [methods/evaluation](https://arxiv.org/html/2504.19413v1).

Question/mechanism: extract, consolidate/update and retrieve salient conversational facts; graph variant adds relations. Comparisons span memory systems, chunked RAG and full context on LoCoMo. Oracles/metrics include reference-answer F1/BLEU and an LLM judge, retrieval-context tokens and latency. Limitations: conversational answer quality is not repository test success; retrieved-token reduction alone is not complete formation/retry economics. Overlap: memory selection, state updates and cost motivation. Our records are caller-supplied and exact; extraction/consolidation and graph reasoning are absent. Confidence: high for mechanism/evaluation distinction; published advantages not locally reproduced.

### R04 — Zep / Graphiti

Preston Rasmussen, Pavlo Paliychuk, Travis Beauvais, Jack Ryan, Daniel Chalef. *Zep: A Temporal Knowledge Graph Architecture for Agent Memory*. arXiv:2501.13956v1, 2025-01-20; preprint, venue not verified. [Paper](https://arxiv.org/html/2501.13956v1), [bibliography](https://arxiv.org/abs/2501.13956), [original Graphiti implementation](https://github.com/getzep/graphiti) (moving default branch, not a pinned reproduction).

Question/mechanism: maintain evolving relational knowledge through temporal graph construction and retrieval, including fact invalidation/history. Comparisons include MemGPT on DMR and memory/long-context settings on LongMemEval; reported outcomes are benchmark answer accuracy and latency, not coding patches verified here. Limitations: extraction/temporal inference can err; deployment and benchmark configurations differ from this SQLite library. Overlap: stale-state handling and retrieval across episodes. Our explicit supersession/fingerprints are narrower than temporal knowledge inference. Confidence: high for overlap, medium for exact implementation parity, low for transferable performance claims.

### R05 — LangGraph persistence/checkpointing

LangChain maintainers. *Persistence* and *Checkpointers*, LangGraph Python documentation, undated; accessed 2026-11-22. [Persistence](https://docs.langchain.com/oss/python/langgraph/persistence), [checkpointers](https://docs.langchain.com/oss/python/langgraph/checkpointers).

Question/mechanism: persist graph execution state/checkpoints by thread and resume execution; documented SQLite saver supports local workflows. Baselines, scientific oracle and comparative metric: not applicable to these API documents. Limitations: exact side-effect/replay semantics depend on the application and implementation; this review does not prove equivalence with our generation guards or crash boundaries. Overlap: durable continuation and recovery are established engineering capabilities. Our CheckpointStore is a bounded state API, not a graph executor. Confidence: high that checkpointing itself is not a novel contribution; comparative durability untested.

### R06 — A-Mem

Wujiang Xu, Zujie Liang, Kai Mei, Hang Gao, Juntao Tan, Yongfeng Zhang. *A-MEM: Agentic Memory for LLM Agents*. arXiv:2502.12110, 2025-02-17; inspected v11, 2025-10-08; source lists NeurIPS 2025. [Bibliography](https://arxiv.org/abs/2502.12110), [paper](https://arxiv.org/html/2502.12110v11).

Question/mechanism: dynamically organize memories as attributed notes, embedding-filtered links and model-driven evolution of earlier notes. Comparisons include ReadAgent, MemoryBank, MemGPT and LoCoMo settings; tasks include conversational QA and DialSim. Metrics include F1, BLEU-1, ROUGE, METEOR, embedding similarity and answer-context token length against reference answers. Limitations: lexical/semantic answer metrics do not establish executable task success; evolving representations add formation cost and possible information loss. Overlap: consolidation and selective retrieval are existing research topics. Our runtime preserves supplied records and has no consolidation algorithm. Confidence: high on mechanism; results not reproduced.

### R07 — LongMemEval

Di Wu, Hongwei Wang, Wenhao Yu, Yuwei Zhang, Kai-Wei Chang, Dong Yu. *LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory*. arXiv:2410.10813, 2024-10-14; v2 2025-03-04; ICLR 2025. [Bibliography](https://arxiv.org/abs/2410.10813), [paper](https://arxiv.org/html/2410.10813v2).

Question/mechanism: evaluate extraction, cross-session/temporal reasoning, updates and abstention; study indexing granularity, key expansion and time-aware retrieval. Comparisons include commercial assistants, long-context readers and retrieval designs. 500 questions use reference answers with a GPT-4o correctness judge; retrieval recall/NDCG supplement answer accuracy. Limitations: judge dependence and conversational tasks; not a coding execution benchmark. Overlap: P2B probes several analogous failure modes with much smaller exact synthetic oracles. Confidence: high on scope and overlap, no score equivalence claimed.

### R08 — LongMemEval-V2

Di Wu, Zixiang Ji, Asmi Kawatkar, Bryan Kwan, Jia-Chen Gu, Nanyun Peng, Kai-Wei Chang. *LongMemEval-V2: Evaluating Long-Term Agent Memory Toward Experienced Colleagues*. arXiv:2605.12493v1, 2026-05-12; preprint, venue not verified. [Paper](https://arxiv.org/html/2605.12493v1), [official project](https://xiaowu0162.github.io/longmemeval-v2/).

Question/mechanism: gather bounded evidence from accumulated web-environment experience; AgentRunbook-R uses differentiated knowledge pools and AgentRunbook-C uses file-based coding-agent evidence gathering. Comparisons include no retrieval, RAG and a coding-agent baseline. 451 questions cover state, workflows, gotchas and premise awareness. Accuracy/query latency are reported; structured answers use deterministic scorers, while gotchas/abstention use an LLM judge. Limitations: using a coding agent to gather web evidence is not software-patch task success. Overlap: context gathering and environment experience substantially precede our broad framing. Confidence: high on protocol; no local reproduction.

### R09 — MERIT cost-aware evaluation (closest evaluation overlap)

Shweta Mishra, Shashank Mishra. *When Does Memory Help? A Cost-Aware Evaluation of Long-Term Memory in Tool-Using LLM Agents*. arXiv:2609.05441v1; source displays submission 2026-07-26 and manuscript “July 2026”; preprint. The identifier/date discrepancy is recorded, not resolved by guessing. [Bibliography](https://arxiv.org/abs/2609.05441), [paper](https://arxiv.org/html/2609.05441v1).

Mechanism/question: measure memory's task utility and cost using episodic instrumented tasks, leak checks, updated facts and corruption controls. Baselines: none, full replay, retrieval, summary, structured update-on-write and hybrid. Three synthetic tool domains use programmatic state-change checks. Metrics: success, utilization/ignore rates, stale harm, tokens/currency and marginal utility per cost. Limitations: synthetic domains, implementation sensitivity, string-based utilization proxy and incomplete external validity. Direct overlap with our economic objective is strong; “task success plus full memory cost” is not defensibly new. Confidence: high on documented overlap, medium on provenance, unverified empirical reproduction.

### R10 — Task-conditioned utility (closest conceptual overlap)

Chih-Hsuan Yang, Anjir Ahmed Chowdhury, Feng Yan, Rajeev Thakur. *What Is This Memory Useful For? Measuring Task-Conditioned Utility in Long-Term Agent Memory*. arXiv:2611.03930v1, 2026-11-02; project labels October preprint/submitted AAMAS 2027, not accepted. [Paper](https://arxiv.org/html/2611.03930v1), [author project](https://chihhsuan-yang.github.io/AAMAS2027-ConditionalMemory/).

Mechanism: task-blind writer, frozen reader, paired with/without memory under identical filler; compare raw, summary and structured representations, bearing/matched-control/random task pairs, with formation/storage/exposure costs. Uses deterministic LongMemEval-V2 subsets plus software/scientific coding checks. Reports paired reward effects, uncertainty and costs. The abstract reports no measurable coding benefit; detailed coding subsets have limited interpretable coverage and scoring caveats. Overlap: task-conditioned omission utility is already directly studied. A gold-answer screen is an evaluation instrument, not a deployable selector. Confidence: high on conceptual overlap, limited on generalizing coding nulls or reproducing estimates.

### R11 — REM: coding-agent lifecycle and selective forgetting

Xinyi Lisa Chen, Pedro Herrero-Vidal, Xiaohan Chen, Xiaojing Yu, Cris Liu, Bingqing Song, Bin Xu, Suleiman A. Khan, You-Lin Chen. *REM: What to Store, When to Recall, What to Forget in Experience Memory for Coding Agents*. arXiv:2610.27377v1, 2026-10-19. Authors list acceptance at NeurIPS 2026 CLEA workshop; conference-side confirmation not checked. [Bibliography](https://arxiv.org/abs/2610.27377), [paper](https://arxiv.org/html/2610.27377v1).

Mechanism: consolidate trajectories into phase documents, condition detailed recall on in-loop struggle, then evict the detailed record after exposure. Baselines/ablations include no memory, raw/summary/oracle retrieval and recall/eviction variations on SWE-ContextBench Lite. Metrics include trajectory match@1, executable resolution, cost-weighted tokens and wall time. Limitations: benchmark/recipient dependence; reported gains are not reproduced here. Overlap: coding-specific memory, failure-triggered recall and selective forgetting already exist. Confidence: high on scope, medium on exact cost coverage and broader generalization.

### R12 — SWE-Bench-CL

Thomas Joshi, Shayan Chowdhury, Fatih Uysal. *SWE-Bench-CL: Continual Learning for Coding Agents*. arXiv:2507.00014v1; page displays 2025-06-13 (identifier/date mismatch retained). Preprint; venue not verified. [Primary record](https://arxiv.org/abs/2507.00014).

Question/mechanism: order software issues chronologically to assess experience accumulation and forgetting; framework includes semantic memory. Proposed comparisons: memory-enabled versus disabled agents. Tasks inherit software-issue execution; reported/proposed metrics include accuracy, forgetting, transfer and tool efficiency. The inspected abstract describes a protocol/preliminary analysis; mature comparative results and exact oracle implementation are **NOT VERIFIED**. Overlap: multi-task coding evaluation itself is not a new gap. Confidence: medium on design overlap, low on performance evidence.

### R13 — MERIT repair agent (different work, same acronym)

Khang Nhat Hoang Vo, Tam Minh Chu, Anh Trac Duc Dinh, Thuyen Vinh Ha Bui, Tho Quan. *Causal Episodic Memory for Feedback-Driven Agent Repair*. arXiv:2608.05906; 2026-08-06, v2 2026-09-10; preprint, venue not verified. [Primary record](https://arxiv.org/abs/2608.05906).

Mechanism: retain prior finalized successful corrections and unsuccessful directions; failure-type-conditioned hybrid retrieval for Text-to-SQL repair. Comparisons include stateless repair, untyped dynamic retrieval and Reflexion-style memory; Spider/BIRD use execution accuracy and inference-cost comparisons. The authors report failure-type benefits are dataset dependent and not reliably separated from untyped retrieval. Limitations: oracle-assisted feedback and SQL-specific setting; exact full cost accounting not audited. Overlap: failure-aware selection and negative experience are established candidate mechanisms. Confidence: medium; abstract-level comparison, no reproduction. Do not confuse this system with R09's benchmark.

### R14 — MemoryCPT

Songxin Lei, Kun Ouyang, Weilin Ruan, Yuqian Wu, Zhijiang Guo, Yushi Sun, Fugee Tsung. *MemoryCPT: An End-to-End Agent Memory Framework for Cost-Performance Trade-off*. arXiv:2608.04843v1, 2026-08-05; preprint, venue not verified. [Primary record](https://arxiv.org/abs/2608.04843).

Question/mechanism: jointly control memory quality and cost using query-agnostic construction distillation and query-aware fused retrieval/summarization, with cost-aware training. Tasks: LoCoMo/LongMemEval; metric includes Quality per Cost. Exact baseline list, judge configuration and cost boundary are **NOT VERIFIED** from the inspected abstract. Limitations: trained/model-dependent pipeline; answer-quality ratios are not automatically our success-constrained objective. Overlap: cost-aware task-conditioned context generation is not new. Confidence: medium on conceptual overlap, low on empirical comparability.

### R15 — Generative Agents

Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai, Meredith Ringel Morris, Percy Liang, Michael S. Bernstein. *Generative Agents: Interactive Simulacra of Human Behavior*. arXiv:2304.03442, 2023-04-07; v2 2023-08-06; venue not independently checked here. [Primary record](https://arxiv.org/abs/2304.03442).

Question/mechanism: persistent observations, synthesized reflections and dynamically retrieved experience for simulated behavior. Baselines: component ablations; evaluation concerns social/individual believability in a simulated town. Metrics/oracle concern behavior assessment, not executable coding requirements; exact evaluator protocol not verified in this abstract review. Limitations: different outcome construct and model-generated reflection. Overlap: episodic storage, consolidation and experience-driven behavior are established. Confidence: high on broad overlap, low on direct benchmark comparison.

### R16 — Reflexion

Noah Shinn, Federico Cassano, Edward Berman, Ashwin Gopinath, Karthik Narasimhan, Shunyu Yao. *Reflexion: Language Agents with Verbal Reinforcement Learning*. arXiv:2303.11366, 2023-03-20; v4 2023-10-10; venue not checked here. [Primary record](https://arxiv.org/abs/2303.11366).

Mechanism: feedback-driven verbal reflection retained in episodic memory between attempts without weight updates. Comparisons vary baseline agents, feedback and reflection; tasks include decision-making, reasoning and code generation. Coding uses test-based correctness/pass metrics; not all task oracles are executable. Limitations: self-feedback quality and added generation/trial costs; exact total-cost ledger not verified. Overlap: remembering failures to avoid repeated mistakes is prior work. Confidence: high on mechanism, medium on transfer to multi-session repositories.

### R17 — Strong retrieval alternatives

Nandan Thakur, Nils Reimers, Andreas Rücklé, Abhishek Srivastava, Iryna Gurevych. *BEIR: A Heterogeneous Benchmark for Zero-shot Evaluation of Information Retrieval Models*. arXiv:2104.08663, 2021-04-17; v4 2021-10-21; NeurIPS 2021 Datasets and Benchmarks. [Paper record](https://arxiv.org/abs/2104.08663), [proceedings](https://datasets-benchmarks-proceedings.neurips.cc/paper_files/paper/2021/file/65b9eea6e1cc6bb9f0cd2a47751a186f-Paper-round2.pdf).

Compares lexical, sparse/dense, late-interaction and reranking approaches over heterogeneous retrieval datasets using relevance judgments and ranking metrics such as nDCG. Shows why BM25 and stronger retrieval controls matter; semantic search is established, not a new contribution. Limitations: retrieval relevance is not downstream coding success and gains are domain-dependent. Confidence: high on baseline relevance; no P2B repair guarantee.

Rodrigo Nogueira, Kyunghyun Cho. *Passage Re-ranking with BERT*. arXiv:1901.04085, 2019-01-13; v5 2020-04-14; preprint status in inspected record. [Primary record](https://arxiv.org/abs/1901.04085). Mechanism: jointly score query/passage candidates; compare retrieval/ranking baselines on passage relevance benchmarks. Ranking metrics evaluate judged relevance, not task execution. Limitation: reranking cannot rescue evidence outside its candidate pool and adds compute. Confidence: high for mechanism, exact benchmark numeric comparisons not reused.

Microsoft. *Hybrid Search Scoring (RRF)*, undated official documentation, accessed 2026-11-22. [Documentation](https://learn.microsoft.com/en-us/azure/search/hybrid-search-ranking). Rank fusion combines independently ranked lists; this documents an established hybrid option, not an original-algorithm citation. Baselines/oracle/experimental metrics: not specified here. No Azure dependency is proposed.

### R18 — Context position and executable software evaluation

Nelson F. Liu, Kevin Lin, John Hewitt, Ashwin Paranjape, Michele Bevilacqua, Fabio Petroni, Percy Liang. *Lost in the Middle: How Language Models Use Long Contexts*. arXiv:2307.03172, 2023-07-06; v3 2023-11-20, record reports TACL acceptance. [Primary record](https://arxiv.org/abs/2307.03172). Controlled context positions/lengths in QA and key-value retrieval expose answer-accuracy sensitivity. Comparators are model/context conditions, not memory products. Limitation: tested models/tasks, no guarantee for current coding agents. Overlap: fixed context length alone is an inadequate experimental control. Confidence: high for design relevance.

Carlos E. Jimenez, John Yang, Alexander Wettig, Shunyu Yao, Kexin Pei, Ofir Press, Karthik Narasimhan. *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* arXiv:2310.06770, 2023-10-10; v3 2024-11-11; ICLR 2024. [Primary record](https://arxiv.org/abs/2310.06770). Issue-to-patch evaluation across Python repositories compares models and reports resolved issues using executable software checks. Limitation: test coverage and public-data contamination; ordinary issue resolution alone does not isolate memory value. Overlap: objective coding-success evaluation already exists. Confidence: high on evaluation concept; no dataset/code imported here.

### R19 — SQLite and serving-layer boundaries

SQLite project. *SQLite FTS5 Extension*, living official reference, accessed 2026-11-22. [Reference](https://www.sqlite.org/fts5.html). Lexical MATCH and BM25 are existing substrate functionality; API documentation has no scientific baseline comparison or task-success oracle. Our tested filtering and source contracts are engineering composition, not a new ranker. Confidence: high; portability still requires local tests.

LMCache, vLLM and SGLang remain an explicitly **NOT VERIFIED IN P2C** serving/cache source queue in the historical register. No claim about their current performance or APIs is made. They are not semantic-memory selection baselines, and no deployment is proposed. Exact compaction prompts/models and licenses of any future imported implementation also remain unverified until a pinned replication plan exists.

## Synthesis and review limits

The broad ideas—persistent agent memory, selective retrieval, evolving state, coding experience reuse, task-conditioned utility and full-cost evaluation—already have direct precedents. Their existence does not prove any proposed policy works here. The candidate distinction must be a measured improvement under explicitly constrained selection-time information and resource budgets, not the phrase “consequence-aware.” See [capability matrix](P2C_NOVELTY_MATRIX.md) and [hypotheses](P2C_HYPOTHESES.md).

No reviewed public result was reproduced. Absence of a matching technique in this bounded search is not proof of novelty. Documentation and preprints can change; precise Git pins, licenses, released traces and implementation-to-paper agreement remain replication tasks. R09/R12 date discrepancies and R10's differing project/preprint dates require bibliographic confirmation before publication. This does not erase the observed conceptual overlap. No third-party claims of superiority were adopted as project facts.
