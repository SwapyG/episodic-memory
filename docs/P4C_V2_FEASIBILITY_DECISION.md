# P4C-V2 — protocol correction and feasibility decision

2026-12-01, Australia/Perth. Primary decision: **BLOCKED — EXPERIMENT NOT DEFENSIBLE.** Close the P4C comparative experiment and request a separate, test-first engineering phase for the real request-ID defect. Do not start another protocol-revision cycle automatically.

The oracle weaknesses are corrected within the tested controller scope. All **343 original tests plus 18 new controller tests pass (361 total)**. The frozen v2 oracle still gives **13/27** on the unchanged target. However, adequate agent read isolation and hard model token/currency admission are not established. A weaker observational comparison would have limited scientific value for this small, already-diagnosed task. This verdict concerns the experiment, **not failure of the episodic-memory implementation**.

No live preparation/comparison, model/API calls, target repair, memory-policy change, deployment or push occurred. This is a source-based review by the current controller, not a claim of independent human review.

## Baseline and unchanged evidence

Starting branch `research/episodic-memory-p2e`, clean HEAD **`20dd7a3ca46515e3d086d0a1c9698c6838e3912e`**, `docs: audit P4C pre-dispatch readiness and record blockers`. There were 152 tracked files; locally recorded upstream was eleven commits behind. No remote state was queried. Read AGENTS, README, the [qualification](P4C_CODING_TASK_QUALIFICATION.md), [pre-dispatch review](P4C_PREDISPATCH_READINESS.md), transport/adapter implementation and existing protocol tests.

Python 3.14.5 / SQLite 3.53.4 / macOS 27.0.1 arm64. The initial complete suite passed **343 tests in 19.719 s**, zero failures/errors/skips and network audit attempts 0. Historical registration/rescore output exactly matches P4C-PREDISPATCH, covering P2A/P2B/P2D-O/P2D-W/P2E-0. No historical campaigns were rerun.

Production transport SHA-256 remains **`223504649d66101c7cd97bfbabb01c97e1ec3d6dea9d42f1acf53e2ae134ca01`**. Source and all existing tests remain unchanged. Public memory status reported healthy schema 3 / FTS5; `memory_search("request")` returned no active records. Original project configuration bytes and database logical contents are checked against the initial inventory; database integrity is OK. No administrative checkpoint is added, to preserve this phase's original-memory isolation requirement. No experimental memory was populated.

Frozen v1 is preserved verbatim in its qualification report at commit **`61aacef83c3e308eeb5c4954e4f02cbfe7c31f21`**. Its extracted Python SHA-256 remains **`d109a584ca5fb3b1cd19b0a4e5a245f63eb0e5dfc3a854bb3d618dcf98396c72`**. The v1 report, original 27 outcomes and historical private receipt manifests are unchanged.

## Oracle v2 freeze and correction

Version **P4C-RPC-ID-001/v2**, executable [scripts/p4c_oracle_v2.py](../scripts/p4c_oracle_v2.py), SHA-256:

`c4474a2cb7600b5e4cd4bd82378b526594916db2154b88a7de46d6059520a6b7`

A local freeze receipt records that hash, source HEAD, case count and resource constants **before v2 was run against the original source**, after controller unit/canary checks. No repaired candidate or live outcome was executed. This report freezes the prospective v2 conditions below at its documentation/controller commit; it does not authorize them. v1 remains a separate historical contract.

| v1 assertion/execution | Exact v2 change | Observed evidence |
| --- | --- | --- |
| Python dictionary equality | Recursive equality requires identical Python types for each decoded JSON value and identical object keys/list shapes | `false` cannot replace `0`; `7.0` cannot replace `7`; follow-up `9000.0` cannot replace `9000`; `-32600.0` cannot replace integer error code |
| Weak initial-ID/Spy metadata comparisons | Initial ID, Spy status/call count and resource constants also use strict types | Boolean call count and float status/constants fail controller tests |
| Candidate imported in controller | Controller imports no candidate modules. Constants and Spy checks run in separate native-sandboxed Python children; wire checks invoke the real candidate launcher in separate children | Original cases complete; controller process remains separate |
| Unbounded subprocess capture | Nonblocking incremental pipe I/O, at most **1,048,576 retained bytes per stdout stream and per stderr stream**; oversized output terminates the process group | Exact boundary accepted; one byte over and floods on either stream fail |
| Only wire children timed | **5 s per child**, **150 s overall execution/admission deadline**, plus bounded cleanup (up to 2 s wait); all 27 rows remain present on exhaustion | Sleeping parent/child and inherited-open-pipe tests produce timeout/failure and cleanup |
| Exceptions or malformed output abort scoring | Malformed JSON/UTF-8/envelope, duplicate keys, nonfinite constants, timeouts, excess output, launch failure and nonconforming return/stderr fail closed | Negative controller tests pass; no result inferred from a missing child report |
| Placement and chmod alone | Existing `codex sandbox` native permissions: read-only filesystem with exactly the disposable case directory writable, network disabled; no unsandboxed fallback | Native canaries deny writes/chmod/unlink to controller/runtime files and writes through a symlink |

All original eight valid-ID cases, seven invalid wire cases, seven pre-dispatch cases and five protocol controls retain their identities/order and expected behavior: **27 total**. The constants guard remains mandatory separately. The Spy now also checks the initialization response, so it does not weaken v1. Actual scoring remains in the parent; children return untrusted observations, not authoritative pass flags. C6–C8 still require original regressions, scope/preservation checks and source review; 27/27 is insufficient by itself.

**Duplicate-key decision:** v2 rejects duplicate keys in **candidate output and worker-result envelopes**, including nested objects, rather than accepting the last value. This removes ambiguous acceptance evidence. It does **not** add a new duplicate-key input task requirement or extra target test case. The existing production parser already rejects duplicate input keys; that behavior is neither repaired nor changed here. Nonfinite response constants are also rejected. General external JSON-RPC conformance is not claimed.

On the original target, constants pass and all children complete within their limits. **13/27 pass, 14/27 fail, exit 1**, with the same case/pass pairs as v1. The eight valid-ID and five protocol controls pass. The invalid wire and no-dispatch/error-shape groups fail. The real defect remains unresolved; the stricter oracle has not concealed it.

Controller scope limitations: the tested native profile permits broad reads and is unsuitable for confidential agent arms. Child code can attempt to forge observations; source review remains necessary. No sandbox escape, malicious native-code, detached-session descendant, signal attack, disk-quota, total child-memory, power-loss or cross-platform security guarantee is established. Captured-stream bounds are not child-memory/disk bounds. Cleanup is tested for descendants remaining in the process group; a local kill is not proof of remote inference cancellation. Only original trusted repository code and explicit synthetic fixtures ran here.

## Actual installed Codex controls

Re-exported installed experimental app-server schemas: **483 JSON files byte-identical** to P4C-PREDISPATCH. Client **`codex-cli 0.171.0-alpha.13.2`**, executable SHA-256 **`f039cb0860f148cd7120a9378d448fab943b29bed0c64ef5df72856e7cc22de3`**. Help/version/schema generation and `codex sandbox` were used, not `codex exec` sessions or an app-server thread. No authenticated model catalog or private auth/session files were read. These are observations of this installed build, not claims about every client/provider.

| Capability | Status | Meaning and limit |
| --- | --- | --- |
| CLI/scaffold binary identity | VERIFIED | Version/hash and generated schemas pinned; service-side instructions are not pinned by a binary hash |
| Requested model | REQUESTABLE BUT UNVERIFIED | CLI/model fields exist; no live request or availability check |
| Reported resolved model string | REQUESTABLE BUT UNVERIFIED | Thread response and rerouting fields exist; no live resolved value observed |
| Immutable backend revision attestation | NOT AVAILABLE | No such supported field/mechanism established in inspected interfaces; an alias is not immutable identity |
| Reasoning effort | REQUESTABLE BUT UNVERIFIED | Request/response fields exist; collaboration settings can override requested settings |
| Provider fallback disable | REQUESTABLE BUT UNVERIFIED | `allowProviderModelFallback` is advertised; actual provider behavior not exercised |
| Native write permissions/network denial | VERIFIED | Non-model canaries under the explicit profile below; not every agent tool surface |
| Full agent tool permissions/read confinement | NOT TESTED | No agent ran; successful profile exposes sibling canaries; deny-by-default attempts aborted |
| Instruction sources | REQUESTABLE BUT UNVERIFIED | Response fields exist; effective shared live instructions have not been inspected |
| Token telemetry interface | VERIFIED | Schema exposes input/cached/cache-write/output/reasoning/total counts; live completeness and attribution NOT TESTED |
| Automatic retries/internal calls | NOT TESTED | No verified zero-retry behavior or complete request counter; top-level launch count is different |
| Controller launch count | VERIFIED | Local controller can count its own children; no automatic launch retry in v2 oracle |
| Local wall-clock stop/child cleanup | VERIFIED | Disposable non-model group tests; actual Codex model tree and remote cancellation NOT TESTED |
| Hard cumulative token/currency admission | NOT AVAILABLE | No supported and tested gate established; config's open-ended fields do not prove such a feature impossible universally |

`model/verification` concerns account/access verification, not backend revision attestation. A disabled-plugin response list is not an effective capability filter, according to its schema. These distinctions from the prior review still hold. No new network documentation lookup or provider request was needed in this phase.

## One prospective v2 feasibility protocol — not dispatchable

This replaces the specific v1 requirements stated here; task C1–C8, the qualified valid/invalid IDs, allowed future patch paths, full ordinary source/Git/report access, B-then-A order and no post-acceptance patch retry remain. The controller would give both arms the same prompt identifying **P4C-RPC-ID-001/v2**, C1–C8 and the frozen v2 oracle, without injecting memory wording into B's prompt. Both receive the same notebook and published task/oracle requirements. Treatment difference is the existing B memory tools; shared instructions must explicitly permit A to work without them.

**Model-equivalence revision:** allow only a *descriptive observational pair* with the same requested model identifier and equal reported resolved identifiers, reasoning effort, provider/service settings and local binary/config/instruction hashes, except the declared B tool difference. Record reroutes/fallbacks; any observed mismatch invalidates comparability. Hidden backend revision equality remains unverified, rather than assumed. Even if all observable settings match, prohibit causal attribution, superiority, generalization or claims that memory caused cost savings. A requested setting is not evidence it was applied. Missing required telemetry or effective permissions stops dispatch. This weaker identity rule does not weaken safety or spending gates.

| Budget/control | Proposed v2 treatment | Enforcement classification |
| --- | --- | --- |
| 1 preparation + B + A, no relaunch | At most 3 controller launches; exclusive attempt markers; stop on denial/failure | Hard controller launch admission is feasible; not a bound on provider-internal calls |
| 10/25/25 minutes, total 60 | Include preparation, persistence, human review and final acceptance within these wall intervals; stop at the first boundary | Local group termination feasible; remote termination/spend not established. Unlike v1, human review is not excluded from total wall time |
| Input 100k/200k/200k; output 8k/12k/12k | Retain 500k/32k overall thresholds; report cached input distinctly | Observable thresholds with possible overshoot, **not hard caps** using verified interfaces |
| Tools 30/80/80, total 190 | Count controller memory formation/updates/checkpoints in preparation; final acceptance in each arm. Count an outer shell call plus each enumerated executable invocation; inability to audit compounds/nesting stops the proposed run | Not a demonstrated complete pre-execution gate; requested/counting rule only |
| Suites 1/3/3, total 7 | Preparation at most 1; each arm at most 2 agent-local plus 1 controller-final suite | Controller-final count enforceable; agent-local admission unverified |
| Automatic model retries 0 | No controller retries; require verified provider/client retry control before dispatch | Requested setting/requirement only for internal retries |
| USD 20 total | Retain required verified rate basis and worst-case reservation; include preparation and B overhead | **Unmeasurable cost / unavailable hard admission** here; subscription access is not zero cost |
| Human review | Prior 30-minute shared and 15-minute B maxima remain subordinate to the stricter stage/60-minute wall caps | Observable manual timing; no hidden exclusion from end-to-end cost |

No relaxation of a currency/token safety requirement is authorized by calling the comparison observational. Token monitoring after a request can overshoot; a 60-minute timer cannot establish a finite economic bound when billing/admission is unknown. Unbounded token/currency risk remains a blocker until separately approved with suitable controls. This review provides no price estimate or provider reservation. Actual experimental tokens, billed/model cost and agent efficiency remain **NOT_MEASURED**.

Stopping rules remain: first time/resource boundary, missing telemetry, inability to enforce required admission, contaminated source, changed oracle/hash, unsafe permissions, unequal facts, provider reroute/mismatch, auth/usage denial or incomplete result. Preserve failures; no restart, fallback, replacement arm or selective rerun. No live runner was built. Given the failed controls and low information value, this proposal is archived as non-dispatchable rather than recommended for another infrastructure cycle.

## Effective sandbox and contamination observations

This phase tested native permissions, not just directories/mode bits. Local `codex sandbox` first reported that a permissions table was required. An explicit read-only permissions table then worked outside the outer sandbox. Two deny-by-default read profiles aborted with exit 134 before producing Python output, including one with expanded system-runtime paths. Their cause was not established; **neither attempt proves successful read isolation**. Nested native sandbox creation inside the outer execution sandbox returned `sandbox_apply: Operation not permitted`; approved outside-outer-sandbox probes still used the inner native profile and disabled network.

The reproducible [native probe](../tests/p4c_sandbox_probe.py) creates only synthetic A/B source/history/report/notebook files, sibling outputs/memory/receipts, a dummy controller artifact, dummy fixed runtime and dummy original-private-store file. No real private store is used as a read canary. With the working oracle profile:

- Both can read their ordinary source/history/report/notebook fixtures.
- Neither can write, chmod or unlink controller/fixed-runtime files; symlink-based writes are denied. Canary bytes remain intact.
- Loopback socket binding is denied; no remote connection is attempted or permission granted.
- **A can read B memory/output/receipt canaries. B can read A output and controller-result canaries. Both can read the dummy original-private-store canary.**

Thus the profile provides useful oracle write protection but fails the experiment's confidentiality requirements. The actual candidate source, full Git history and reports remain available; they were not suppressed to favor memory. Functional fixed-runtime/store separation was already demonstrated in P4C-PREDISPATCH and remains preserved, but it does not fix this read exposure. Real model tool paths, authentication/cache/log isolation and effective per-tool permissions were not tested. No general sandbox platform was built. Without demonstrated confidential read confinement, neither experimental arm may be dispatched.

## Information equivalence and honest formation cost

Prospective representation **`p4c-common-notebook/v2`**: a canonical UTF-8 JSON notebook, at most **8,192 total bytes including metadata**, available byte-for-byte to A and B with identical full Git history. It contains explicit current/past records, source references and observed revisions/capture provenance, supersession edges, pending steps and public controller settings. At most four initial records plus two authentic corrections; each text at most 2,048 UTF-8 bytes. Serialization/metadata count toward the notebook cap. There is no assumption that six maximum-sized texts fit. Overflow stops preparation without truncation, omission, paraphrase or a larger hidden B representation.

B's memory writes are a deterministic field projection of these shared entries: identical text/source reference, publicly listed ID/kind and explicit predecessor; no added inference, hindsight labels or oracle-priority metadata. Runtime-required bookkeeping is mechanical and listed for both arms. Pending steps/checkpoint state must also appear in the shared notebook. At most two checkpoint generations use actually computed compatibility metadata. Neither the old project corpus nor administrative checkpoints are imported. The existing memory API/policy remains fixed; no new production representation or selection code was added.

A synthetic **650-byte** representation check confirmed identical A/B serialization and source/text/supersession projection, including Unicode. Oversized single text and total-notebook overflow were rejected. This demonstrates representation feasibility only. **REAL NOTEBOOK NOT FORMED**: no authentic common live preparation occurred, and no task facts or outcomes were invented for memory. Future real parity would require source review and a frozen source-equivalence map before continuation; a schema check does not establish that equivalence.

Count creation, source checking, transcription, initial/update writes, status/search calls, checkpoint saves, failed attempts, maintenance and human work. Show common cost in each standalone-arm estimate and once in actual campaign spend; B persistence is additional. Byte counts are not tokens. A source/notebook baseline may already possess every useful fact and is allowed to win. Missing historical formation effort cannot be replaced with zero.

## Scientific value and closure

| Question | Assessment |
| --- | --- |
| Does the task need long-horizon memory? | Unproven and unlikely to be established here: one localized handler defect, already diagnosed with an explicit oracle and narrow patch scope |
| Does a common notebook provide the necessary information? | The proposed design intentionally gives A all relevant facts, plus source/Git/reports; no unavailable historical dependency is demonstrated |
| What might a difference measure? | At most the convenience/overhead of the existing retrieval interface under this scaffold, mixed with cache/order/service effects; not memory quality or a causal memory benefit |
| Can added overhead be measured? | Local calls, bytes and process time can be measured; prior isolated lifecycle checks support this. Real formation effort and model tokens/currency are unmeasured |
| Is the maintenance task authentic? | Yes: committed source history and reproduced behavior. It is one small real task, not evidence representative of multi-session agent work |
| Is direct engineering more useful now? | Judgment: yes. A bounded test-first repair addresses an actual protocol reliability defect with clearer value than further control infrastructure for one pair |

One fixed-order pair has no independent sample replication, significance claim or generalization basis. Strong notebook controls are a feature of fair comparison, not a problem to remove. The remaining safety/isolation costs are disproportionate to the narrow observational inference. **Recommend closing P4C and separately authorizing the real repair**, using the original behavior contract and type-strict tests. No target solution is implemented here, and this recommendation does not authorize one.

## Tests, files and reproducibility

Versioned changes only:

- [Oracle v2](../scripts/p4c_oracle_v2.py): dedicated offline controller, no runtime import in the parent.
- [18 controller tests](../tests/test_p4c_oracle_v2.py): exact typing, original case coverage, parser failures, limits, malformed output and process cleanup.
- [Opt-in native probe](../tests/p4c_sandbox_probe.py): synthetic write-protection/read-exposure witness; not a model session or default unittest.
- This decision report and minimal [README](../README.md) status update.

Observed commands/results:

```sh
git status --short --branch
git log -1 --format='%H %s'
PYTHONPATH=src python3 tests/run_offline.py > .local/p4c-v2-20261201/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4c-v2-20261201/history.log
cmp .local/p4c-predispatch-20261130/history.log .local/p4c-v2-20261201/history.log
codex --version
codex sandbox --help
codex exec --help
codex app-server generate-json-schema --experimental --out .local/p4c-v2-20261201/client-schema
PYTHONPATH=src python3 -m unittest discover -s tests -p test_p4c_oracle_v2.py -v
python3 tests/p4c_sandbox_probe.py .local/p4c-v2-20261201/reproducible-canaries
python3 scripts/p4c_oracle_v2.py . --scratch-parent .local/p4c-v2-20261201
PYTHONPATH=src python3 tests/run_offline.py > .local/p4c-v2-20261201/full-tests.log 2>&1
python3 -m py_compile scripts/p4c_oracle_v2.py tests/test_p4c_oracle_v2.py tests/p4c_sandbox_probe.py
git diff --check
```

Baseline: **343/343, 19.719 s**. Final full suite: **361/361, 21.267 s**, zero failures/errors/skips, network audit attempts 0. The opt-in native probe exited 0 with the denied-write and exposed-read findings above. Native sandbox commands require a host that permits sandbox creation; when nested creation is denied, they do not silently run the target without the sandbox. v2 baseline oracle exits **1 intentionally**, with constants verified and 13/27 behavior checks passing. All existing tests remain byte-identical. No passing repaired candidate or live-agent success is claimed.

Final preservation/structural checks passed with `PYTHONPATH=src python3 .local/p4c-v2-20261201/final_checks.py`: **151/152 initial tracked files unchanged**, only README updated plus the four new files above; **65 local links** resolve; prior README history rows and usage examples remain intact. Source, original tests, v1 bytes, v2 frozen hash, real config and primary DB logical contents are preserved. Historical private manifests verify **42 + 27 + 21 + 12 + 505 files**. Code fences, syntax, whitespace and a narrow credential-literal scan pass; this is not comprehensive secret detection. Runtime tests were not repeated for documentation edits; the subsequently added standalone native probe was executed separately.

Private receipts under `.local/p4c-v2-20261201/` retain initial/freeze hashes, logs, capability schema, canary results and parity check. Their **508-file** completion manifest SHA-256 is **`94ae782a3e5912be1f9482bdb09e6646d3a70606bd9b42a4190da8e6c6d111a7`**; it covers top-level receipts and generated schemas, excluding itself, later commit receipts and disposable fixture trees. They are intentionally not committed; a clone contains the oracle/tests/report but not raw local verification artifacts. Hashes establish byte identity, not independent authenticity. The reviewed local commit SHA is returned separately to avoid self-reference. There is no GitHub push. Stop after P4C-V2.
