# P2A frozen baselines — p2a-1

All methods operate on explicit typed evidence records with exact source wording. “Full history” means the complete eligible record history in this controlled manifest, not an arbitrary transcript or future agent history. Every generated source event has one record. Eligibility is the existing P1B/P1C current-context rule: same target project, active/not superseded, and null or matching current fingerprint. Provisional and stale evidence is excluded. No production runtime code is modified.

| ID / frozen version | Policy |
| --- | --- |
| B0 / full-1 | Include every eligible record in visible ingestion order. Serialize the entire envelope. If it does not fit, return overflow with required bytes and no usable partial output. |
| B1 / recent-1 | Traverse the complete eligible pool in reverse ingestion order. Greedily include whole records that fit the byte budget, skipping oversized records and continuing. No query, semantic relevance or oracle input. |
| B2 / fts-1 | Use unmodified P1B literal-term FTS retrieval, eligibility before LIMIT, BM25 ascending and BINARY ID ties, cap 50. Greedily include whole retrieved records that fit, without backfill beyond the cap. |
| B3 / current-v1 | Call unmodified ContextAssembler: stable mandatory-first order, P1B-ranked optional evidence, exact serialization, native omission metadata and RequiredContextOverflow. |

B0/B1 enumerate actual stored records using public get_record, respecting final runtime state. B2/B3 use the existing SQLite FTS implementation. No embeddings, extraction, summarization, new scoring algorithm, query rewriting or case-specific tuning is introduced. Stable baseline identifiers are distinct from implementation file hashes; both are bound into results.

The same visible input and byte cap are supplied to every applicable method. B0/B1/B2 emit the same record fields and JSON envelope keys as format-1 context, with empty in-payload omissions. B3 retains its existing omission metadata. B1/B2 omissions can be inferred from considered candidates but are not serialized as extra model context. All actual metadata bytes count. This native-format difference may affect rankings at tight budgets; this is not an equal-content-length experiment, and no padding or favorable budget adjustment is applied. Source IDs have identical fixed-length representations in every arm.

Caller-mandatory contracts change the definitions of recency and plain lexical retrieval. B0–B2 are explicitly inapplicable whenever visible pins are nonempty; B3 is tested for all-or-overflow. This avoids silently adding mandatory-first behavior to other baselines or counting their inapplicability as failure/success. Applicable denominators and inapplicable counts are reported separately; no overall aggregate should hide that difference. Ordinary recall cases have no pins, even when the oracle requires evidence.

Candidate truncation counts all eligible literal FTS matches using a scoped diagnostic count query, then compares with min(50, matches). This diagnostic is not fed into selection. For B0/B1 candidate truncation is undefined. B3's cap includes hits already pinned; no hidden backfill occurs. FTS corpus statistics can reflect retained historical/foreign records as in the production contract; content isolation does not promise statistical isolation.

Latency includes each baseline adapter, validation/hydration, serialization and diagnostic match-count query where applicable; fixture ingestion, scorer work and the shared recovery subprocess are excluded. These instrumented timings are not isolated engine latency or evidence that one method is faster. Calls run after ingestion with uncontrolled OS caches; repeated calls are warm, not independent cold trials. Phase 2A reports mechanics only and does not run a comparative benchmark campaign.
