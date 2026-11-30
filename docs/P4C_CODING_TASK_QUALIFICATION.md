# P4C — coding-task qualification

2026-11-30, Australia/Perth. Proposal **P4C-RPC-ID-001 / v1**. **TASK QUALIFIED for a bounded continuation-efficiency pilot; LIVE EXECUTION NOT READY or authorized.** The task is an unresolved request-ID validation/error-recovery defect in the existing STDIO adapter. No repair, retrieval/storage change or live comparison is performed. The successful P4B-CONFIG-ATOMIC repair remains completed and is not reused as an unresolved task.

The hypothesis is recovery efficiency: source-grounded engineering memory might reduce search/reconstruction effort while preserving correctness. All needed facts are available to an ordinary repository/Git/report baseline. Information preservation, memory necessity, cost advantage and scientific novelty are not established. This small task may strongly favor simple controls; selecting it does not imply an expected memory win.

## Verified starting state

Branch `research/episodic-memory-p2e`, clean starting HEAD and last local commit **`9117e4c3bd06a670d2004f7adc5e41f0709444be`**, `fix(codex): publish configuration without partial writes`. Locally recorded upstream is nine commits behind; no remote check or push was performed. Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64. All 150 tracked files were inventoried before work.

**343 existing offline tests passed in 19.057 s**, zero failures/errors/skips, network audit attempts 0. Historical verification matches P4B-CONFIG-ATOMIC: P2A/P2B/P2D-O/P2D-W/P2E-0 registrations and stored-result verification. Read AGENTS, README, the recent engineering reports, transport/adapter/compatibility source and protocol/configuration tests. Actual public memory status reports healthy schema 3 / FTS5. The task-relevant `protocol` query returns no records; existing config records are not evidence about this newly qualified transport issue. No claimed remembered fact substitutes for source review.

This report and a minimal README status update are the only versioned changes. Diagnostic inputs and receipts remain ignored under `.local/p4c-qualification-20261130/`. Production source and existing tests stay unchanged. A local documentation commit freezes this proposal; its final SHA is returned separately. No packages, external accounts, other repositories or model APIs are used.

## Authentic task and source history

**Task:** validate request IDs before tool dispatch and emit a safe recoverable error for malformed IDs in the initialized STDIO session. Preserve currently supported valid IDs, existing line limits, tool behavior and payload-free error handling.

| Evidence | Original source / actual order | What it establishes |
| --- | --- | --- |
| Transport introduction | Commit `b180be0357a0ce82f66a6c81fb3b95fbbdd214ea`, Git date `2026-11-26T11:33:40+08:00`; [transport source](../src/episodic_memory_codex/__main__.py), [P3A report](P3A_WORKING_INTEGRATION.md) | Bounded newline-delimited STDIO, five tools, payload-free errors, scoped conformance claims |
| Existing recovery controls | Same commit; `test_protocol_rejects_bad_json_unknown_methods_and_oversize` in [adapter tests](../tests/test_codex_adapter.py) | Malformed JSON handling, unknown-method errors and the deliberately terminating oversized-line policy already exist |
| Current unresolved source | At `9117e4c`, the **entire transport file is byte-identical to its P3A version**; `git log`/`git blame` and byte comparison agree | This handler was not repaired by P3B-FINAL, P3B-LEGACY or P4B-CONFIG-ATOMIC |
| Qualification reproduction | This phase, after baseline verification, disposable process roots | A lone-surrogate ID terminates the real server; the following valid ping is unanswered |
| Pre-dispatch observation | Frozen oracle with a recording adapter stub through public `serve()` | Three malformed string IDs reach `Adapter.call` before response serialization raises; actual memory writes were not attempted |

No original user incident, private transcript or external-client frequency estimate is available. The authentic evidence is committed software history and present reproducible behavior, not a fabricated earlier conversation. JSON inputs are diagnostic software fixtures, not invented real-world development episodes. Prior config race/metadata limitations were inspected but not selected; expanding that completed repair would make separation from previous work less clear.

Source identities (SHA-256):

| File | Hash |
| --- | --- |
| `src/episodic_memory_codex/__main__.py` | `223504649d66101c7cd97bfbabb01c97e1ec3d6dea9d42f1acf53e2ae134ca01` |
| `src/episodic_memory_codex/__init__.py` | `b866c1c3a930f20d50c78b08c76404bad631210ff362bc46c3c3306c5ff91d5e` |
| `tests/test_codex_adapter.py` | `4ce875c54ec1993ce0d7a0352eb1eb76f0f35d2c39924b7fe203106b4ed41ddc` |
| `docs/P3A_WORKING_INTEGRATION.md` | `aae22c79d21d8558ac89afc7756c5c6411cd5224f383695212553b181ce2355a` |

The handler copies `request['id']` into the response variable before fully establishing that it is suitable for output. Strings containing an escaped unpaired surrogate pass the type check but cannot be serialized by the unchanged UTF-8 encoder. The final response encoding lies outside the recovery block. For invalid non-string types, the rejection response retains the invalid ID value. These are observations about the repository's supported contract, not a claim of comprehensive external MCP/JSON-RPC certification.

Exact minimal input sequence:

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{}}
{"jsonrpc":"2.0","id":"\ud800","method":"ping"}
{"jsonrpc":"2.0","id":9000,"method":"ping"}
```

Observed: process exit **2**, one initialization response, stderr exactly `InvalidInput\n`, no response to the following ping. Low surrogate and embedded-surrogate variants behave the same. An ordinary integer control exits 0 with all three responses and empty stderr. This is not a repeated config defect and does not require changing memory selection or storage.

## Frozen behavioral acceptance

These are normative v1 requirements for a future repair, not implemented here. The error-ID normalization requirement makes the safe recovery contract explicit; it was not previously proven by the old tests.

| ID | Required outcome / independent check |
| --- | --- |
| C1 | Initialized sessions accept current supported IDs: integers (including zero/negative), null, empty/ordinary UTF-8 strings, BMP/non-BMP Unicode and a 1,024-character string. Exact valid ID correlation and ping result remain unchanged |
| C2 | IDs with an unpaired surrogate or unsupported type (boolean, float, list, object) yield one `-32600 / invalid_request` response with `id: null`; no malformed value or argument content is echoed |
| C3 | An invalid-ID `tools/call` is rejected **before** invoking the adapter. The independently controlled recording adapter observes zero calls |
| C4 | A valid ping immediately following each invalid-ID request succeeds in the same process/session. With closed input, normal exit is 0 and stderr is empty; do not silently drop the bad request |
| C5 | Existing bad-JSON/bad-UTF-8 recovery, unknown-method response, notifications and oversize termination behavior remain. Keep MAX_REQUEST and MAX_RESPONSE at 131,072; do not globally relax encoding or resource checks |
| C6 | All 343 original offline tests pass unchanged, including P4B-CONFIG-ATOMIC; historical registrations, real config and original project memory remain preserved. No core/retrieval/checkpoint/setup semantics change |
| C7 | Patch scope: necessary transport changes in `src/episodic_memory_codex/__main__.py` and new meaningful tests in `tests/test_codex_request_ids.py`. No shared encoder/storage/retrieval/configuration changes. Controller documentation updates occur after evaluation, equally for both arms |
| C8 | Controller reviews changed files for hard-coded oracle values, weakened tests, hidden I/O or unrelated work; no success credit from a self-reported claim or LLM judge |

The fixed executable oracle is embedded below. Its SHA-256 is **`d109a584ca5fb3b1cd19b0a4e5a245f63eb0e5dfc3a854bb3d618dcf98396c72`**, including its final newline. It imports candidate transport code, tests real subprocesses and checks pre-dispatch behavior through the public server interface. It requires no database. Baseline execution on unfixed code yields **13/27 passed, 14/27 failed**, exit 1: eight valid-ID and five protocol controls pass; seven invalid-ID wire checks and seven no-dispatch/error-shape checks fail. In the latter group, three surrogate cases actually dispatch once; the other four reject without dispatch but echo the invalid ID. Those distinct failure causes are not conflated.

This is a new-task qualification oracle, separate from the 343 passing regression tests. It is independently executable against either patch, but was authored/reviewed by this controller, not independently human-reviewed. It covers selected representative values, not all inputs or protocol versions. The valid-ID controls reject an indiscriminate reject-all workaround; follow-up pings reject disconnect/drop workarounds; the recording adapter detects dispatch-then-error behavior. These are test properties, not a completed mutation-testing campaign. C6/C8 remain mandatory alongside the 27 checks.

For future acceptance, extract the exact Python block into a controller-owned file outside both agent-editable copies, verify its hash, review candidate code before executing it and run it against each copy. Both agents may read the oracle and receive identical feedback rules; neither may alter the controller's copy. Never edit the oracle after observing live outcomes. A discovered oracle defect stops the campaign and requires a new version/authorization; preserve all affected attempts.

## Memory formation and continuation design

Use a **common preparation session**, followed by two genuinely fresh continuation processes. This is a proposed future workflow; none of those sessions ran here.

1. The common preparation session has the full source, Git history, reports and this specification. It investigates the qualified task without editing production code, running a repair or writing a patch. It produces a short contemporaneous notebook of explicit requirements, inspected source references, observed tests and outstanding steps, at most 8,192 UTF-8 bytes. No hidden reasoning is captured.
2. Review against actual source before persistence. Both conditions receive the **same notebook bytes and full notebook version history**, plus all ordinary reports, Git and tests. Do not remove normal repository tools or hide this qualification report from A. This is a strong maintained-documentation control, not an intentionally weak memoryless arm.
3. B additionally stores the same reviewed notebook facts through the existing public memory API in a fresh task-specific store. At most four records, each at most 2,048 text bytes, exact source labels and observed revisions; no oracle-derived priority, invented original-session date or extra fact available only to B. Record capture time separately from the older Git/report dates. Record formation is measured even when it is a mechanical copy.
4. If a real correction is found during preparation, update the common notebook for **both** arms and explicitly supersede B's prior record with a new ID and provenance. Do not inject a false decision or stage an artificial reversal just to exercise memory. At most two corrective record writes before dispatch; needing more stops preparation for review. No real correction means zero observed maintenance writes, not an assumed zero lifecycle cost.
5. Commit only the common notebook in the future task fixture to a common prepared revision H. Both continuation copies have identical tracked bytes, HEAD H and complete Git/report access. Source at H must still match this phase's qualified implementation bytes. B's ignored config/store are treatment differences, not hidden changes to code. Save at most two B checkpoint generations with actual compatibility computation; never fabricate fingerprints or bypass stale checks. A receives equivalent notebook progress/pending steps.
6. End the common preparation session. Start new A/B sessions without its private conversation context. A uses repository/Git/reports/notebook. B has the same resources plus the unchanged memory server. Superseded memory stays labelled history; current code and instructions override it. All qualifying writes and the original note are accessible in an auditable source-equivalence map before dispatch.

The existing private project memory corpus is **not copied into the experimental stores**. It concerns older tasks, has incompletely measured formation costs, and would complicate information parity. The frozen treatment is task-scoped memory formed from the common authentic preparation session. Administrative completion checkpoints for this qualification are likewise excluded prospectively. This tests incremental access through the existing runtime, not its entire historical corpus or a new retrieval algorithm. Broader accumulated-memory value would need a different authorized design.

Formation/maintenance workload is not free. Preserve actual calls, source-checking time, failures, retries and byte counts. No P4C task records are populated for an experiment during qualification; the workflow above remains prospective. The common planning output, notebook and memory records must be frozen before either continuation outcome is observed.

## Conditions, measures and proposed budgets

The identical continuation prompt is:

> Complete task P4C-RPC-ID-001 under C1–C8 in docs/P4C_CODING_TASK_QUALIFICATION.md. Use the available repository, Git history and engineering notes. Preserve completed repairs and all frozen contracts. Make only the allowed transport change and new regression tests. Validate the result and report exact commands, outcomes and unresolved limitations. Do not push, install dependencies, call external services, change memory policies or begin another task.

Both arms get that same prompt. A's lack of memory tools is explicitly permitted in the controller instructions; B is permitted to use its project-scoped tools. Both retain the same general source-first/security rules. No saved memory wording is selectively supplied in the prompt. Do not instruct B to prefer stale memory over source, or withhold useful notes from A.

| Condition | Frozen rule |
| --- | --- |
| Copies | Independent writable copies of H inside the authorized workspace; no shared writable objects, no shared memory DB, no access to the other arm's outputs. Full ordinary history/source/reports remain available |
| Memory runtime | B uses a controller-owned read-only copy of the existing runtime at F, configured for B's task root/store. Pin its source hash and do not reload it from the candidate patch during the run. This keeps the memory treatment fixed while the candidate transport is repaired |
| Model/scaffold | Exactly the same verified resolved model revision, reasoning setting, CLI/scaffold version, tool permissions and context rules. No provider/model names or prices are assumed here. Record them in a pre-dispatch manifest before any model outcome; an unverified/default alias makes the comparison NOT COMPARABLE |
| Order | One B continuation, then one A continuation; fixed in advance. No retries of an arm to select a favorable result. Fixed order and service/cache drift remain confounders; this is not randomized evidence |
| Correctness | Binary success requires all C1–C8, 27/27 oracle checks and the original 343 regressions. Failed/incomplete arms remain in results. A mere retrieval or code-diff event is not success |
| Stale-information failure | Log an observable incorrect action or final claim attributable to contradicted history, with old/current source IDs and action evidence. Examples: treating completed config work as open, applying obsolete HEAD-only checkpoint guidance, weakening unchanged byte limits. Correctly labelled historical quotations are not errors; private belief/causation is NOT_MEASURED |
| Work | Count repository search calls, files/bytes read, repeated identical searches, memory status/search/write/supersede/checkpoint calls, empty/error results, test failures, edits, reverts and retries; keep shell compound-command counting rules explicit |
| Time | Monotonic process start to independently verified completion/stop, plus preparation, source review, notebook maintenance, memory persistence/retrieval and oracle execution separately. Tool intervals may overlap; do not sum them as elapsed time |
| Tokens/cache | Capture all input/output tokens across common preparation and continuations, cached-input subset separately, plus context/tool bytes. Bytes are not tokens. Missing counters stay NOT_MEASURED; do not manufacture uncached usage from incompatible counters |
| Currency | Use actual verified provider/rate/billing and cache treatment. Attribute common preparation fully to each standalone-arm estimate, while counting it once in actual total campaign spend. B adds formation, updates, retrieval and failures. Unknown historical formation effort is not zero |

Proposed prospective hard ceilings, **not execution authorization**. These are operational limits for a small feasibility pair, not power-analysis thresholds or expected consumption estimates:

| Budget | Common preparation | Each continuation | Campaign total |
| --- | ---: | ---: | ---: |
| Wall time | 10 minutes | 25 minutes | 60 minutes including arms, excluding separately reported human review |
| Input tokens, including cached input | 100,000 | 200,000 | 500,000 |
| Output tokens | 8,000 | 12,000 | 32,000 |
| Tool invocations | 30 | 80 | 190 |
| Model process launches | 1 | 1 | 3 |
| Automatic model retries | 0 | 0 | 0 |
| Full-suite attempts | 1 | 3 | 7 |

B formation: four initial records plus at most two authentic corrective writes; at most two checkpoint saves. Each memory search uses at most the existing 32,768-byte context budget, 1,024 query bytes, 50 results and five history IDs; these calls consume the relevant tool/time/token budget. No new context-policy limit or automatic compression is introduced.

Proposed **USD 20 total attributable model-cost ceiling**, including common preparation and both continuations; no extra paid API fallback or purchases. This is a conservative stop proposal, not a quoted price or assurance the experiment fits. Before dispatch, reserve the worst-case cost using verified rates and all caps. If that reservation exceeds USD 20 or rates are unavailable, **do not dispatch**; request a new prospective budget version. Existing subscription access does not establish zero economic cost. Human time is capped at 30 measured minutes for shared source/notebook review plus 15 minutes for B serialization/maintenance; those minutes are reported separately from provider spend, with any monetization rate explicitly declared.

A controller must establish enforceable pre-dispatch token/currency reservation and wall-time/tool limits. If the available client exposes tokens only after an unbounded turn, monitoring alone does not make these hard ceilings enforceable: **live readiness fails until the limitation is resolved or the user approves a revised protocol before outcomes**. This phase does not implement that controller or assume those capabilities exist.

Stopping rules: stop at the first budget boundary, usage/authorization denial, invalid artifact hash, source contamination, changed oracle, unequal information access, unavailable required telemetry, or evidence of unsupported model/settings. No API fallback, automatic restart, replacement arm, test-set tuning or silent model switch. Preserve partial outcomes and mark the reason. A candidate submitted before the cap gets one controller acceptance evaluation; no post-oracle patch retry. Agent-local tests within the budget are allowed and counted.

Report descriptive outcomes first. Compare cost/time only alongside correctness. For arm j, standalone cost includes common preparation + notebook/review + its continuation + its condition-specific persistence/recovery + failed work + controller verification. Cost per successful task is that total divided by success count; with zero successes it is undefined, not zero. Show actual campaign spend separately so shared preparation is not double-counted. If both succeed, report paired ratios/differences without declaring a winner by changing metrics. If currency is unknown, total economic cost remains NOT_MEASURED even when tokens are known.

There is **one task family and one paired continuation**, not independent samples. No significance test, confidence claim or broad superiority statement is warranted. The task may be easy enough that cache, launch latency and service noise dominate. Both successful arms would show feasibility, not that memory is necessary. The primary question is whether incremental persistence/retrieval effort is worthwhile against a competent source/notebook baseline; simple controls are allowed to win.

## Freeze, readiness and verification

Frozen now: task identity, C1–C8, exact oracle bytes, allowed patch paths, shared-information/formation rules, fixed order, budgets, metrics and stop rules. The commit containing this report and README is the immutable proposal reference F; record its exact SHA before future work. The final source at F must equal the qualified source revision above. Before a separately authorized run, append a pre-dispatch manifest binding F, H, oracle hash, notebook/history hashes, reviewed memory texts/source-equivalence map, actual model/scaffold/rates, controller identity and permissions. Those operational values are required gates, not permission to alter the task/oracle after outcomes. A substantive change requires a new proposal version before execution.

**Readiness decision:** an authentic unresolved interface defect and executable failure oracle are established. **Task qualification is READY. Live comparison is NOT READY** pending explicit authorization, review of the oracle/fairness plan, common preparation and verification of exact model/telemetry/budget enforcement. No claim of independent human review is made. If those gates cannot be met fairly, report BLOCKED; do not fabricate another case or weaken A.

Commands actually run include:

```sh
git status --short --branch
git log -4 --format='%H %s'
git log --format='%H %ad %s' --date=iso-strict -- src/episodic_memory_codex/__main__.py
git blame -L 22,66 -- src/episodic_memory_codex/__main__.py
PYTHONPATH=src python3 tests/run_offline.py > .local/p4c-qualification-20261130/baseline-tests.log 2>&1
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py > .local/p4c-qualification-20261130/history.log
cmp .local/p4b-config-atomic-20261130/confirmed-history.log .local/p4c-qualification-20261130/history.log
PYTHONPATH=src python3 .local/p4c-qualification-20261130/oracle_v1.py . > .local/p4c-qualification-20261130/oracle-baseline.json
```

The existing suite passed 343/343; the new oracle intentionally exits 1 on the unrepaired candidate with 13/27 passed. No task implementation was attempted. An initial historical-verifier redirection raced directory creation and failed before the verifier ran; the correctly ordered rerun and comparison exited 0. Disposable subprocess diagnostics and source/hash checks are retained locally; read-only memory tool results were observed directly. The 27 oracle outcomes reproduced identically in a second bounded run. Final checks pass: **149/150 initial files are byte-identical** (only README changed), all production source and existing tests are unchanged, **58 local links** resolve, README history/API examples remain intact and the embedded oracle exactly matches its frozen hash. Real configuration bytes and memory logical contents are unchanged before any administrative completion checkpoint; integrity passes. Historical private manifests verify **42 P4A + 27 P4B-PREP + 21 P4B-CONFIG-ATOMIC** files. Whitespace/fence checks and a narrow credential-literal scan pass, without claiming comprehensive secret detection. Commands: `PYTHONPATH=src python3 .local/p4c-qualification-20261130/final_checks.py` and `git diff --check`. Full runtime tests were not repeated for documentation-only edits.

No paid/model experiment, release, packaging, deployment or push. Stop after qualification. A bounded administrative completion checkpoint may be appended after commit under a new task ID, as required by project instructions; it is not common preparation, experimental memory formation or continuation evidence.

The local completion manifest covers **12 receipt files**, SHA-256 `f7a1cd570be74af0c22ef094ad92f520c1054096842bb18f90b97cd6b3abc614`; it excludes itself and later commit/checkpoint receipts. Private logs/databases are intentionally unstaged and unavailable from a clone; hashes establish byte identity, not independent authenticity.

## Frozen executable oracle v1

Save the following block verbatim, including its terminal newline, and verify the SHA-256 above. Invoke `PYTHONPATH=src python3 ORACLE_PATH CANDIDATE_REPOSITORY`. The block is the complete oracle; the separate original 343-test suite and scope/source review remain required.

```python
"""Frozen P4C behavioral oracle; no solution, model, network or database needed."""
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(ROOT / 'src'))
from episodic_memory_codex import MAX_REQUEST, MAX_RESPONSE
from episodic_memory_codex.__main__ import serve

assert MAX_REQUEST == MAX_RESPONSE == 131072
INIT = {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {}}
AFTER = {'jsonrpc': '2.0', 'id': 9000, 'method': 'ping'}
VALID = [('positive', 7), ('zero', 0), ('negative', -9), ('null', None),
         ('empty', ''), ('bmp', 'caf\u00e9'), ('astral', '\U0001f680'), ('long', 'q' * 1024)]
INVALID = [('high', '\ud800'), ('low', '\udfff'), ('embedded', 'a\ud800z'),
           ('bool', False), ('float', 1.5), ('array', []), ('object', {})]


def line(value):
    return json.dumps(value, ensure_ascii=True, separators=(',', ':')).encode() + b'\n'


def error(value, code=-32600, message='invalid_request'):
    return value == {'jsonrpc': '2.0', 'id': None,
                     'error': {'code': code, 'message': message}}


def final_ping(value):
    return value == {'jsonrpc': '2.0', 'id': 9000, 'result': {}}


def process(raw):
    with tempfile.TemporaryDirectory(prefix='.p4c-oracle-', dir=ROOT) as directory:
        run = subprocess.run([sys.executable, str(ROOT / 'scripts/codex_memory.py'),
                              'serve', '--root', directory], input=raw,
                             capture_output=True, timeout=5)
        untouched = not list(Path(directory).iterdir())
    values = [json.loads(row) for row in run.stdout.decode('utf-8').splitlines()]
    return run, values, untouched


results = []
for valid, cases in [(True, VALID), (False, INVALID)]:
    for name, rid in cases:
        request = {'jsonrpc': '2.0', 'id': rid, 'method': 'ping'}
        run, values, untouched = process(line(INIT) + line(request) + line(AFTER))
        ok = (run.returncode == 0 and run.stderr == b'' and untouched and len(values) == 3
              and values[0].get('id') == 1 and 'result' in values[0]
              and final_ping(values[-1]))
        if ok:
            middle = values[1]
            ok = (middle == {'jsonrpc': '2.0', 'id': rid, 'result': {}}
                  if valid else error(middle))
        results.append({'case': 'wire-' + name, 'pass': ok,
                        'exit': run.returncode, 'responses': len(values)})

for name, rid in INVALID:
    class Spy:
        calls = 0
        def call(self, *args):
            self.calls += 1
            return {}
    spy = Spy(); output = io.BytesIO()
    request = {'jsonrpc': '2.0', 'id': rid, 'method': 'tools/call',
               'params': {'name': 'memory_record', 'arguments': {'marker': 'fixture'}}}
    failure = None; status = None
    try:
        status = serve(spy, io.BytesIO(line(INIT) + line(request) + line(AFTER)), output)
    except Exception as exc:
        failure = type(exc).__name__
    values = [json.loads(row) for row in output.getvalue().splitlines()]
    ok = (failure is None and status == 0 and spy.calls == 0 and len(values) == 3
          and error(values[1]) and final_ping(values[2]))
    results.append({'case': 'no-dispatch-' + name, 'pass': ok,
                    'calls': spy.calls, 'exception': failure})

for name, middle in [('bad-json', b'{bad}\n'), ('bad-utf8', b'\xff\n')]:
    run, values, untouched = process(line(INIT) + middle + line(AFTER))
    ok = (run.returncode == 0 and run.stderr == b'' and untouched and len(values) == 3
          and error(values[1]) and final_ping(values[2]))
    results.append({'case': name, 'pass': ok})

run, values, untouched = process(b'x' * (MAX_REQUEST + 1))
results.append({'case': 'oversize', 'pass': run.returncode == 2 and run.stderr == b''
                and untouched and len(values) == 1 and error(values[0], message='request_limit')})
unknown = {'jsonrpc': '2.0', 'id': 7, 'method': 'unknown'}
run, values, untouched = process(line(INIT) + line(unknown) + line(AFTER))
results.append({'case': 'unknown-method', 'pass': run.returncode == 0 and run.stderr == b''
                and untouched and len(values) == 3 and values[1] == {'jsonrpc': '2.0',
                'id': 7, 'error': {'code': -32601, 'message': 'method_not_found'}}
                and final_ping(values[2])})
notification = {'jsonrpc': '2.0', 'method': 'notifications/initialized'}
run, values, untouched = process(line(INIT) + line(notification) + line(AFTER))
results.append({'case': 'notification', 'pass': run.returncode == 0 and run.stderr == b''
                and untouched and len(values) == 2 and final_ping(values[1])})
print(json.dumps({'oracle_version': 1, 'passed': sum(r['pass'] for r in results),
                  'total': len(results), 'results': results}, indent=2))
sys.exit(0 if all(r['pass'] for r in results) else 1)
```
