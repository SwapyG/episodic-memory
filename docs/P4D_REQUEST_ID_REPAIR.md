# P4D — STDIO request-ID reliability repair

2026-12-01, Australia/Perth. **PASSED within the tested request-ID contract.** The transport validates an ID's exact type and UTF-8 encodability before assigning the response correlation ID or invoking the adapter. Invalid IDs receive a null-ID `-32600 / invalid_request` error and the session continues. The unchanged frozen v2 oracle passes **27/27**; **379 offline tests** pass, including all 361 original tests and 18 new regressions.

The P4C comparative experiment remains closed. These are functional engineering results, not evidence of memory efficiency, necessity, universal protocol compliance or scientific superiority. No live agent/model comparison, deployment, release or push occurred.

## Verified baseline

Branch `research/episodic-memory-p2e`, clean starting HEAD **`9c3c9e954caa53e1070a4564edef966a46fd5ddf`**, `test(research): correct P4C oracle and close feasibility review`. Initial inventory: 156 tracked files. Locally recorded upstream was twelve commits behind; no remote query or publication occurred. Read AGENTS, README, all three P4C reports, the actual v2 oracle and controller tests, transport implementation and existing adapter/protocol tests.

Environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64. The unchanged baseline passed **361 tests in 20.781 seconds**, zero failures/errors/skips; network audit attempts 0. Historical registration/rescore verification matches P4C-V2. Original project configuration bytes and memory logical contents were inventoried; SQLite integrity was OK. Public memory status was healthy schema 3 / FTS5, and `memory_search("request")` found no active records. Source inspection, not invented memory, supplied the repair evidence.

| Artifact | SHA-256 |
| --- | --- |
| Original transport | `223504649d66101c7cd97bfbabb01c97e1ec3d6dea9d42f1acf53e2ae134ca01` |
| Repaired transport | `fe3ef143ab3dd878df36834a86e744d76fe9c02da1748392086b7cdae4a6b634` |
| Frozen v2 oracle, unchanged | `c4474a2cb7600b5e4cd4bd82378b526594916db2154b88a7de46d6059520a6b7` |
| Frozen embedded v1 oracle, unchanged | `d109a584ca5fb3b1cd19b0a4e5a245f63eb0e5dfc3a854bb3d618dcf98396c72` |

## Original failure mechanisms

Before any source edit, the existing v2 oracle reproduced **13/27 passed, 14 failed, exit 1**, with its constants guard passing. A separate diagnostic exercised public `serve()` with a recording adapter and launched the real CLI in disposable roots using initialization, malformed-ID `tools/call`, then a valid ping. No real memory database was used by these diagnostics.

| Invalid ID | Adapter calls in public-server Spy | Real process exit / stderr | Invalid ID echoed? | Following ping? |
| --- | ---: | --- | --- | --- |
| Unpaired high surrogate | 1 | 2 / `InvalidInput` | No response for malformed request | No |
| Unpaired low surrogate | 1 | 2 / `InvalidInput` | No response for malformed request | No |
| Embedded surrogate | 1 | 2 / `InvalidInput` | No response for malformed request | No |
| Boolean false | 0 | 0 / empty | Yes | Yes |
| Float 1.5 | 0 | 0 / empty | Yes | Yes |
| Array | 0 | 0 / empty | Yes | Yes |
| Object | 0 | 0 / empty | Yes | Yes |

The original handler assigned `rid` before completing validation. Unsupported non-string types raised an error while leaving that invalid value in `rid`, so the error echoed it. Surrogate-containing strings passed the type check, could reach `adapter.call`, and then failed in strict UTF-8 response serialization outside the request-validation block. The process exited after its initialization response, leaving the following ping unanswered. The Spy observation establishes dispatch ordering; it does not claim an actual real-store write occurred.

## Test-first evidence and minimal repair

Created [tests/test_codex_request_ids.py](../tests/test_codex_request_ids.py) first. Its initial run on the unchanged transport executed **18 test methods in 0.572 s**, exiting 1 with **22 failures and 11 errors**. These are unittest failure/error counts including individual subtests, not 33 separate test methods. A local red-evidence receipt records the original transport hash, test-file hash and failing-log hash before production editing. The test file then remained unchanged through green verification.

The only production edit is in [the transport](../src/episodic_memory_codex/__main__.py):

```python
request_id = request.get('id')
if request_id is not None and type(request_id) not in (str, int): raise InvalidInput('invalid id')
if type(request_id) is str:
    request_id.encode('utf-8')
# Keep error correlation null until the ID is safe to serialize.
rid = request_id
```

`rid` already starts at `None` for each request. Unsupported types raise the existing typed validation error before assignment. Strict string encoding raises the existing `UnicodeError` family inside the already-present validation handler, also before assignment. There is no new exception catch, coercion, replacement encoding, global Unicode relaxation or oracle-specific special case. Validation precedes initialization state changes, method routing and adapter dispatch. A valid ID remains available for unrelated later validation errors, preserving existing correlation behavior.

After this edit, the same **18 tests passed in 0.581 s**. They cover:

- Valid positive/zero/negative integers, null, empty/ordinary strings, BMP/non-BMP Unicode, 1,024-character ASCII and astral strings, exact ID types, and valid adapter dispatch.
- High/low/embedded surrogates, both booleans, several floats including signed zero, arrays/objects with synthetic payload markers; exact integer error code, null ID, no dispatch or marker leakage.
- Real-process malformed-ID recovery, valid-ID round trips, valid escaped surrogate pairs, multiple errors in one session, invalid initialization, and every existing dispatch route.
- Preservation of valid IDs on unrelated errors, missing-ID/notification behavior, exact 131,072-byte request boundaries with ASCII and multibyte IDs, existing oversize termination, and propagation of an unexpected adapter `RuntimeError`.

All seven original reproduction cases now show **zero Spy dispatch calls**, no Spy exception, process exit 0, empty stderr, exactly three responses, no invalid-ID echo and a successful following ping. The frozen oracle was not modified: **27/27 pass**, constants pass, exit 0.

## Separate source review against C1–C8

Reviewed the exact patch separately from test execution against the [qualified requirements](P4C_CODING_TASK_QUALIFICATION.md). The frozen acceptance oracle supplies an unchanged external check of the implementation. This review was performed by the same assistant; no independent human or second-agent review is claimed.

| Requirement | Evidence / review finding |
| --- | --- |
| C1: valid-ID preservation | Exact-type assertions and real-process tests; no conversion of integers, strings or null; valid surrogate pairs decode to ordinary Unicode |
| C2: rejection/error shape | Invalid ID never enters `rid`; exact null ID, integer -32600 and fixed message verified; no malformed payload echo |
| C3: pre-dispatch rejection | Spy observes zero calls for malformed IDs; validation is visibly above all method dispatch branches |
| C4: session recovery | Following pings succeed in public-server and fresh subprocess tests; repeated malformed requests do not terminate the session |
| C5: compatibility/limits | Shared encoder, parser, tool definitions, exception handlers and limits unchanged; notifications, unrelated error correlation and oversize behavior tested; frozen compatibility controls pass |
| C6: regression/preservation | All original 361 tests pass unchanged; history, real config and original memory contents preserved; core/setup/retrieval/checkpoint code untouched |
| C7: scope | Only production transport plus the new request-ID test file; documentation changes limited to this report and README |
| C8: exact patch review | No oracle-value branches, hidden I/O, network calls, test weakening or unrelated changes. No new broad exception swallowing; unexpected implementation failure still propagates |

The patch adds one UTF-8 validation pass and a temporary encoded string for string IDs. Accepted request input remains bounded by the existing 131,072-byte line cap; valid string-ID UTF-8 bytes cannot exceed the corresponding bounded JSON request. No new persistence, dependency, unbounded input read or response-building loop was added. The temporary encoding result is discarded; the existing response encoder remains strict. No performance improvement or latency benchmark is claimed from test timings.

Scope limits remain: representative tests do not establish universal JSON-RPC/MCP conformance, every Python/platform version, all possible application payloads or hostile-process safety. Valid request IDs are deliberately echoed for correlation; this is not general-purpose secret redaction. Valid-ID application response failures and unrelated response-size policies are unchanged. The oracle's previously documented sandbox, process-group and adversarial-worker limitations remain. Passing it is a scoped functional result.

## Verification commands and observed outputs

From the repository root; private receipts are under `.local/p4d-20261201/`:

```sh
git status --short --branch
git log -1 --format='%H %s'
PYTHONPATH=src python3 tests/run_offline.py > .local/p4d-20261201/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4d-20261201/history-before.log
cmp .local/p4c-v2-20261201/history.log .local/p4d-20261201/history-before.log
python3 scripts/p4c_oracle_v2.py . --scratch-parent .local/p4d-20261201 > .local/p4d-20261201/oracle-before.json
PYTHONPATH=src python3 .local/p4d-20261201/reproduce.py > .local/p4d-20261201/reproduction-before.json
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_request_ids.py -v > .local/p4d-20261201/request-id-red.log 2>&1
# Production edit occurs here; test and oracle bytes remain unchanged.
PYTHONPATH=src python3 -m unittest discover -s tests -p test_codex_request_ids.py -v > .local/p4d-20261201/request-id-green.log 2>&1
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex*.py' -v > .local/p4d-20261201/adapter-tests.log 2>&1
PYTHONPATH=src python3 tests/run_offline.py > .local/p4d-20261201/full-tests.log 2>&1
PYTHONPATH=src python3 .local/p4d-20261201/reproduce.py > .local/p4d-20261201/reproduction-after.json
python3 scripts/p4c_oracle_v2.py . --scratch-parent .local/p4d-20261201 > .local/p4d-20261201/oracle-after.json
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4d-20261201/history-after.log
cmp .local/p4d-20261201/history-before.log .local/p4d-20261201/history-after.log
python3 -m py_compile src/episodic_memory_codex/__main__.py tests/test_codex_request_ids.py
git diff --check
```

| Check | Result |
| --- | --- |
| Original regression baseline | 361 passed, 20.781 s |
| New tests before repair | 18 methods; 22 failures / 11 errors across methods/subtests, 0.572 s; expected exit 1 |
| Same new tests after repair | 18 passed, 0.581 s |
| All Codex adapter/transport tests | 121 passed, 7.723 s |
| Complete offline suite after repair | **379 passed, 21.967 s**; zero failures/errors/skips; network audit attempts 0 |
| Frozen v2 oracle before / after | **13/27 → 27/27**; constants verified both times; expected exit 1 → 0 |
| Historical verification | Before/after byte-identical; P2A/P2B stored results independently rescored, P2D-O/P2D-W/P2E-0 registrations preserved |
| Syntax / diff whitespace | Passed |

Native oracle commands ran with approved execution outside the outer sandbox because macOS blocks nested sandbox creation. Their actual candidate children still used the existing native profile, disabled network and disposable writable case roots. No model session or paid/API fallback was involved. Adapter/full-suite checks ran offline; recorded times are local test durations, not agent-efficiency measurements.

## Preservation, readiness and stop

Authorized files: this report, minimal README update, `src/episodic_memory_codex/__main__.py`, and new `tests/test_codex_request_ids.py`. Frozen oracles/reports, all existing tests and historical research contracts remain unchanged. Original configuration and memory logical contents remain unchanged; integrity is OK. No administrative memory write was needed for this bounded repair; preserving C6's original-store contents takes precedence over the generic checkpoint workflow here. Private databases, synthetic diagnostic receipts and logs remain ignored and uncommitted.

**Review decision: PASSED for P4D.** The real request-ID defect is repaired within the stated supported contract. P4C remains closed; its isolation, cost-measurement and scientific-value findings are not reversed by this functional fix. Release/package readiness, broader client/platform conformance, remaining configuration concurrency/metadata limitations and evidence of practical memory value remain separate unresolved matters. No release or further phase is authorized by this result.

Final checks passed with `PYTHONPATH=src python3 .local/p4d-20261201/final_checks.py`: **154/156 initial tracked files unchanged**, only README and transport updated plus the two new files; **61 local links** resolve. All existing tests remain unchanged, and the new test file is byte-identical to the red run. Historical private manifests verify **42 + 27 + 21 + 12 + 505 + 508 files**. Real configuration and primary DB logical contents are unchanged; integrity is OK. Syntax, whitespace, code fences, README history/examples and a narrow credential-literal scan pass, without claiming comprehensive secret detection. Full runtime tests were not repeated for documentation-only edits.

The **16-file** private receipt manifest `.local/p4d-20261201/completion-manifest.json` has SHA-256 **`fc8585e2e92ff7fe1efe06aa91d9365ec4cb95f80748ca18da95fbbfd4bc4004`**. It excludes itself and later commit receipts; a checkout does not include those logs/databases. Hashes prove byte identity, not independent authenticity. The final commit SHA is returned separately to avoid self-reference. Stop after P4D. No push, release, deployment, new dependencies or automatic next phase.
