# External review packet — EXTERNAL REVIEW PENDING

No independent reviewer has evaluated these materials. Self-review and repeated tests do not constitute independent validation.

Start with [protocol](P2E_0_PROTOCOL.md), [information inventory](P2E_0_INFORMATION_DEPENDENCY.md), [fair controls](P2E_0_BASELINE_FAIRNESS.md), [scenario](../benchmarks/p2e0/scenario.json), [implementation/oracle](../src/episodic_necessity/pilot.py) and [tests](../tests/test_necessity.py). The report records commits, verification and outcomes. The materializer provides a reviewer-inspectable working repository with full Git history; only registered trusted variants may be executed.

Task: add export_many while keeping byte-identical version-1 semantics and the scoped version-2 exception. Accepted behaviors are exact interface/compatibility contracts, not a reference AST. Oracle checks two public regressions and generated/morphological behavior in one private method. Unknown candidate sources are rejected as untrusted, not graded incorrect. Current isolation is inadequate for arbitrary agent code.

Adversarial review checklist:

- Can a competent developer solve the task from DESIGN, wire.py and Git? Yes, by inspection; actual reader success/time is not measured.
- Would a short notebook retain the decisive facts? Yes, all original observations fit; the runtime receives no unique fact.
- Is the requirement necessary? Correct legacy bytes are necessary to satisfy the stated hash contract. Private historical recall is not necessary when current documentation states it.
- Could better instructions suffice? The README already gives the request, with DESIGN specifying compatibility. This is a legitimate negative control.
- Is there semantic leakage? Source and public tests intentionally expose constraints; that is legitimate evidence. The evaluator/candidate are not OS-isolated, and author-visible fixed seeds permit overfitting. Do not let a future agent read the outer catalog/oracle.
- Are we measuring retrieval or task execution? Neither agent retrieval nor agent execution: only trusted-code behavioral qualification and formation setup are measured.
- Is memory worth its cost? Unmeasured. No human effort, model usage, reconstruction cost or reader benefit is established.

Evidence labels: observed local freeze/restore incident and actual test/verifier outputs are verified observations; exporter domain and sessions are constructed assumptions; avoiding future compatibility mistakes via memory is a hypothesis; superiority, reader success and full economics are unmeasured. The rejected global migration is synthetic, not an actual customer incident.

Limitations: one authored calibration, two short Git commits, no independent author/reviewer, no real external source outage, no uniquely session-only task fact, limited mutation diversity and unsafe arbitrary-code execution boundary. Review should be allowed to conclude that ordinary repository hygiene/notebooks suffice, or that the next investment should be protocol replication rather than more retrieval machinery. No new phase is authorized by this packet.
