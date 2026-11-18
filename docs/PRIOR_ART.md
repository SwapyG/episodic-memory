# Prior-art evidence register

## Evidence policy and Phase 0.5 limits

No web pages, papers, external repositories, or APIs were accessed in Phases 0 or 0.5, in accordance with the no-API and repository-only research constraints. Consequently, this document is a research queue, not a verified literature review. The named systems come from the requested scope. Descriptions below are **unverified working characterizations**, not factual findings or citations.

No URLs, paper titles, author lists, quotations, dates, versions, benchmark numbers, or licensing assertions are supplied from uncertain recollection. Before relying on any entry, obtain permission for external research, inspect primary documentation/source and relevant papers, and record an exact URL, version/commit, access date, supported claim, and limitations. Absence of evidence here does not imply a system lacks a capability.

## Evidence table

| System / topic | Working characterization (UNVERIFIED) | Relevance to this project | Evidence available in Phase 0 | Verification required |
| --- | --- | --- | --- | --- |
| Mem0 | May provide extraction, storage, and retrieval of agent/user memories. | Compare record lifecycle, contradiction/update policies, and full extraction economics. | Name supplied in task only; no primary source inspected. | Official repository/docs and papers: exact version, local mode, dependencies, model calls, evaluation design, license. Do not assume server-free operation. |
| Letta | May provide persistent agent state and mechanisms for managing memory/context. | Compare agent-managed memory, continuation state, and context policies. | Name supplied in task only; no primary source inspected. | Official source/docs and relevant publications: memory tiers, persistence contracts, provider coupling, local requirements, benchmarks, license. |
| Context compaction | A family of approaches that may summarize, prune, or restructure history to fit a context budget; not one standardized product. | Strong baseline and compression-fidelity/cost comparison. | Topic supplied in task; no specific implementation selected. | Identify exact public compactor and version, prompts, trigger rules, retained raw evidence, calls, token accounting, and recovery behavior. |
| LMCache | May target reuse/offloading of inference KV cache. | Distinguish compute reuse from semantic memory and examine cache economics. | Name supplied in task only; no primary source inspected. | Official source/docs/papers: supported backends, cache identity/eviction, hardware requirements, costs, benchmark conditions. No local deployment proposed. |
| vLLM | May be an inference-serving runtime with memory/cache scheduling features. | Understand serving-layer effects and future controlled cache studies. | Name supplied in task only; no primary source inspected. | Official docs/source/papers: exact cache behavior/configuration, counters, version, hardware and serving assumptions. Not a Phase 0/1 dependency. |
| SGLang | May provide inference execution/serving with prefix reuse mechanisms. | Study ordering and cache reuse separately from memory selection. | Name supplied in task only; no primary source inspected. | Official docs/source/papers: prefix/cache semantics, invalidation, metrics, version, hardware, benchmark conditions. Not a Phase 0/1 dependency. |
| SQLite FTS5 | Proposed lexical substrate; external documentation and ranking semantics remain UNVERIFIED. | Minimal local persistence/retrieval candidate. | Phase 0.5 observed create/insert/literal MATCH on Python 3.14.5 / SQLite 3.53.4 in memory only. This is a local observation, not literature verification. | Official SQLite FTS5, transaction, PRAGMA and foreign-key documentation; Python sqlite3 documentation; disk/locking/ranking tests. |
| Earlier episodic-memory experiments | Historical references, not validated evidence. | May later inform hypotheses with authorized access. | No artifacts supplied or inspected. | User-provided provenance, code/data/configs, full costs, oracles, and independent reproduction. Never access Helmric directories. |

## Comparison rubric

For each future verified system, separate architecture claims from measured results. Record memory unit, extraction/update mechanism, retrieval policy, context assembly, temporal treatment, source fidelity, restart semantics, local dependencies, privacy boundary, model coupling, and license. For each measured claim record workload, success oracle, strong baselines, tuning budget, sample size, statistical uncertainty, and total cost coverage.

A semantic-memory system, a context compactor, and a KV-cache runtime operate at different layers. Any future comparison must identify which layer is changed and hold the others constant where possible. Public benchmark numbers are not directly transferable to this project. This register supports no novelty or superiority conclusion.

## Primary-source queue (not accessed or bibliographically verified)

- Mem0: maintainer-owned source repository, official API/local deployment documentation, and maintainer-linked evaluation paper/artifacts.
- Letta: maintainer-owned source, official persistence/memory documentation, and linked research publications with reproducible evaluation artifacts.
- Context compaction: official documentation and source of the specific baseline selected later, including actual compaction prompt/trigger configuration; no single generic citation establishes all compactors' behavior.
- LMCache: maintainer source, official architecture/configuration documentation, and linked cache evaluation artifacts.
- vLLM: maintainer source, official prefix-caching/scheduling documentation, and linked inference evaluation artifacts.
- SGLang: maintainer source, official cache/runtime documentation, and linked evaluation artifacts.
- SQLite/Python: official FTS5, transaction, foreign-key, PRAGMA, and Python sqlite3 transaction-control documentation for the versions actually tested.

Resolve exact source locations and revisions during future authorized verification. This list deliberately names source owners/types without fabricating URLs, paper titles, or measured results. No novelty claim is supported.
