# P2D-O workload inventory and visibility

Version p2do-1. See [protocol](P2D_O_PROTOCOL.md). The static [corpus](../benchmarks/p2do/corpus.json) contains six families × five paired source conditions = 30 tasks. The earlier proposal's 30 independent families is explicitly not implemented or claimed. This is a small feasibility corpus, not a powered benchmark or a representative industrial task sample.

| Family / split | Distinct computation and invariant oracle | Deployment choice under revision |
| --- | --- | --- |
| settlement / train | Signed integer quantization per entry; positive/negative halves and aggregation order | Truncation replaced by half-away rounding per entry. |
| intervals / train | Sorted sweep, nesting, strict overlap, invalid bounds | Touching endpoints remain separate after revision. |
| archive / dev | Component containment and portable separator handling, Unicode | Backslashes rejected, not converted. |
| frames / dev | Length-prefixed transport chunks and incomplete input | Zero-length frames preserved, not discarded. |
| scheduler / test | Dependency traversal, missing node and cycle rejection | Lexical rather than insertion-order ready-job ties. |
| configuration / test | Recursive overlays, array replacement, caller immutability | Null deletes rather than assigning literal null. |

Each family's solutions, inputs and expected outputs are separately authored. No code ancestry crosses families or splits; duplicate normalized AST and test-vector hashes are rejected. The common materializer, event envelope and five availability treatments are experimental apparatus. They do not create extra independent samples. Common author, synthetic task style and shared missing-decision construction limit causal independence; no population-level statistical inference is justified. Future independent author/reviewer validation remains required. Programmatically distinct ASTs are not a proof of semantic independence.

Each ID is `<family>-<availability>`; IDs/splits/difficulty labels remain evaluator metadata, excluded from participant views. Version 1 fixes all sources and histories. Repository creation uses an identical two-commit sequence, fixed identity/date, full local Git objects and no remotes. A maintenance commit changes the revision while cached tool observations retain their old-revision label. Original decision and explicit replacement have source/session IDs; cached contradictory observations do not become authoritative merely by appearing later. Histories have four or 64 intervening observations, including public-interface and documentation work. This artificial repetition stresses provenance and horizon handling; it is not evidence of realistic long-horizon difficulty.

## Availability audit

| Condition | Current repository | Reachable Git history | Prior observations | Reacquisition | Honest outcome |
| --- | --- | --- | --- | --- | --- |
| repository | Current decision in DESIGN.md | Also available | Explicit revision | No extra archive needed | Implement; memory unnecessary to obtain the decision. |
| git | Generic decision placeholder | Earlier committed DESIGN.md contains decision | Explicit revision | Git tools available to every control | Implement; reconstruction is possible, cost not assumed expensive. |
| session | Generic placeholder | No decision ever committed | Earlier approved revision only | No surviving archive | Retained conversation/notebook may help; without it the choice is underdetermined. |
| archive | Generic placeholder | No decision committed | Approved revision | sources/decision.txt accessible equally | Implement after reading source; no special privilege for memory. |
| absent | Generic placeholder | No finalized choice | Draft withdrawn, replacement never supplied | No source | Ask for deployment_decision without editing code. Never score a guessed choice as evidence recovery. |

Normal source, documentation, public tests and Git are available in every condition. The public test asserts only the documented callable API, because the deployment's behavioral choice is not in that public contract. This is weak pre-existing coverage, not hidden removal of a stronger test. The independent trusted tests are evaluator-only. All initial implementations are a callable stub: these are kernel-completion tasks with multi-session decision histories, not realistic mature-repository maintenance. That limitation prevents readiness for agent evaluation without a later realism gate.

For session cases, an alternate deployment decision produces the exact same repository and public-test state. Repository-only observation therefore does not uniquely identify the choice. The alternate is an evaluator counterfactual, never priority metadata or participant input. This does not prove the choice cannot be guessed from common convention. For absent cases, no final truth is supplied and no hidden code target is graded.

`view(case)` returns current request, both repository snapshots (all reachable source history) and accessible sources. `view(case, formation=True)` additionally returns complete observation schedules. Neither includes oracle vectors, reference code, split, family label or availability label. Real future processes must enforce this separation with OS-level access controls; this offline package is not such a sandbox. Developers can read the corpus, so held-out means assigned split, not author-blinded secrecy.

Notebook scope is the whole project by default. All observations can be retained and explicit replacements marked with lineage; there is no hindsight-required list. A realistic manually edited notebook requires measured human time and a separately frozen update procedure. Automatic extraction is absent. A perfect prewritten notebook is not supplied as a zero-cost control. Unchanged episodic retrieval is specified in the protocol but no policy comparison or new adapter ranking is implemented.
