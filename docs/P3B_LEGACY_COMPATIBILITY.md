# P3B-LEGACY — checkpoint compatibility repair

2026-11-29, Australia/Perth. **P3B-LEGACY ACCEPTANCE PASSED within the supported legacy classification below.** The reported ordinary-string caller-key collision is repaired; existing valid v1 envelopes remain readable. Arbitrary historical caller objects cannot universally be distinguished from malformed envelopes. The conservative rejection boundary and its compatibility cost are explicit below. No model session, API experiment, P3C, deployment or push.

Initial clean branch: `research/episodic-memory-p2e`; HEAD: `4c15b05b7676702e312c3a35ff47b0482d5e6803`. No staged or untracked files. Read AGENTS, README, [P3B](P3B_REAL_REPOSITORY_ACCEPTANCE.md), [P3B-R](P3B_R_LIVE_ACCEPTANCE.md), [P3B-FINAL](P3B_FINAL_AGENT_ACCEPTANCE.md), adapter/compatibility code, public checkpoint types/store and relevant tests. Baseline: **299 passed in 17.672 s**, zero failures/errors/skips, network attempts 0. Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64. The interruption left source unchanged; work resumed against the same clean HEAD. Ignored receipts retain their original directory name `.local/p3b-legacy-20261127/`.

## Reproduction and classification

In a disposable non-Git project, public `CheckpointStore.checkpoint()` stored this exact canonical representation:

```json
{"caller_state":{"adapter_checkpoint_version":"ordinary user field"},"pending_steps":[]}
```

Core `resume()` returned the exact original caller object. Public `Adapter.call('memory_checkpoint', {'action':'resume','task_id':'legacy'})` instead raised `SchemaIncompatible('unsupported adapter continuation format')`. The adapter's former `if 'adapter_checkpoint_version' in envelope` sent every occurrence of that key into strict envelope validation, including ordinary historical caller data. No real project checkpoint was altered for reproduction.

The persisted core format is 1 in database schema 3. Modern adapter saves use three top-level fields: integer `adapter_checkpoint_version=1`, string `repository_state`, string `caller_state_json`. Legacy and modern writes use the same public persistence API and core format; neither has authenticated writer/creation-path metadata. Before changes, the real database contained seven checkpoints: two unwrapped legacy objects and five adapter-v1 envelopes, all core format 1. Their values were inspected locally, not published as raw private state.

The repair adds one classifier in [the adapter](../src/episodic_memory_codex/__init__.py) and replaces one branch predicate. All subsequent validation, core persistence, tracked-state sampling and save behavior remain unchanged.

| Top-level stored caller object | Classification and result |
| --- | --- |
| No envelope keys | Legacy; exact caller object returned only under existing non-Git/unverified compatibility |
| String-valued `adapter_checkpoint_version`, no `repository_state` or `caller_state_json` | Legacy, including unrelated fields/nested JSON; original values retained |
| Either structural field present, or a non-string version marker | Envelope candidate; exact three-key shape, integer version 1, string fields, repository compatibility and bounded decoded object must all validate |
| Valid v1 envelope | Unwrap exact caller object; preserve all existing compatibility checks |
| Unsupported identifiable version, missing fields, extra fields, wrong types or invalid inner JSON | `SchemaIncompatible`; no legacy fallback |
| Legacy object in a Git project | `StaleCheckpoint`; missing historical tracked-state evidence is not invented |

Only top-level keys are classified. Arbitrary metadata-like keys inside nested caller objects are not interpreted. New saves still wrap the full caller object in existing v1 format, so a modern caller can use these keys without collision.

**Unavoidable ambiguity and compatibility cost:** a lone string marker, including `{"adapter_checkpoint_version":"99"}`, is treated as legacy; it could also be the remainder of a truncated unsupported string-tagged object. Those identical bytes cannot establish intent. Conversely, an unwrapped legacy caller legitimately using `repository_state` or `caller_state_json` now enters strict envelope validation and may be rejected; these previously ambiguous shapes are conservatively reserved. Numeric/non-string marker-only objects remain rejected, including `{"adapter_checkpoint_version":99}`. A legacy object byte-identical to a valid v1 envelope will still be interpreted as that envelope. No claim of universal recovery for arbitrary legacy objects is made.

There is no migration, new discriminator, silent rewrite or deletion. Native core recovery still returns the original validated legacy object, including ambiguous patterns; any future conversion of reserved legacy shapes requires explicit source-grounded review, outside this repair. A modified stored row with an unchanged digest is rejected by the core before classification. SHA-256 is not authentication: an actor able to rewrite both data and hashes can defeat that integrity signal. Completely erased envelope structure with recomputed integrity cannot be identified by this adapter.

## Test-first evidence and coverage

Added [19 public-interface regression tests](../tests/test_codex_legacy.py) before modifying source. The initial 144-file hash inventory was identical at the red run. New suite against the original code: **19 tests, 1.580 s, failures=4, errors=8** (failure count includes malformed-envelope subcases). The exact collision test failed with the original `SchemaIncompatible`; missing-marker structural envelopes also demonstrated the old permissive fallback.

The first post-fix run had one fixture error: adding a SQLite trigger was itself rejected by the strict schema verifier. The fixture was corrected to deny checkpoint insertion through SQLite's authorizer, without a schema change. Its preservation assertion remains, and the expected exception was narrowed to `StorageFailure`. A subsequent 19-test pass exposed unclosed fixture connections; explicit closing corrected that cleanup. No old test changed or assertion was weakened. Final new suite: **19 passed in 1.824 s**, with resource warnings promoted to errors and none observed.

| Requirement / gate | Tests and observed evidence |
| --- | --- |
| A: original tests preserved | 299 original tests byte-identical; included in final suite |
| B–C: reproduction and red before fix | `test_legacy_string_version_collision_round_trips`; retained reproduction and red receipts |
| D: supported legacy recovery | `test_plain_legacy_exact_round_trip_and_no_rewrite`, string collision, nested values, byte/depth/node limits |
| E: existing v1 envelopes | `test_existing_v1_envelope_returns_caller_not_wrapper`, `test_existing_v1_git_envelope_stale_and_restored` |
| F: tracked-state/eligibility checks | Legacy Git collision refuses verification; v1 tracked edit rejects and exact restore recovers; superseded references rejected; all 22 prior adapter checkpoint tests pass |
| G: malformed/unsupported state | Identifiable malformed fields, unsupported versions, invalid/truncated inner JSON, core digest corruption; original core corruption tests unchanged |
| H: generations/transactions | Legacy-to-modern append, expected-generation conflict, exact replay; denied insertion retains prior checkpoint; existing crash/transaction tests pass |
| I: separate processes | Trusted core writer process followed by fresh STDIO legacy resume; distinct STDIO modern save/resume processes with exact state and generation |
| J: full regression | 318 pass, zero failures/errors/skips; offline network attempts 0 |
| K: frozen artifacts | Historical verifier output identical; original runtime/research source preserved |
| L: isolation | Foreign project/other task logical database dump unchanged by resume; real database/config unchanged; typed CLI error omits canary |
| M: minimal repair | 16 added lines, one changed branch; no schema/save/retrieval/compatibility-helper changes |
| N: ambiguity | `test_ambiguous_string_only_is_legacy_but_structural_keys_are_reserved`; explicit limitations above |

State tests cover exact 8,192-byte combined adapter save boundary and one byte over, legacy state above that newer adapter ceiling but within the original 64 KiB core contract, excess depth/nodes, nonfinite/out-of-range numbers and malformed decoded state. Original core bounds still govern legacy data; this repair does not impose the newer save ceiling retroactively. Tests use disposable local stores; raw SQL is confined to corruption/isolation fixtures and read-only inspection of the authorized project.

## Exact verification and real-project compatibility

Commands executed from the repository root (logs retained in the ignored evidence directory):

```sh
PYTHONPATH=src python3 tests/run_offline.py
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_legacy.py' -v
PYTHONPATH=src python3 -W error::ResourceWarning -m unittest discover -s tests -p 'test_codex_legacy.py' -v
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_codex_*.py' -v
PYTHONPATH=src python3 -m unittest discover -s tests -p 'test_checkpoint*.py' -v
PYTHONPATH=src python3 .local/p2e1-20261124/verify_history.py
cmp .local/p3b-legacy-20261127/baseline-history.log .local/p3b-legacy-20261127/final-history.log
python3 -m compileall -q src/episodic_memory_codex tests/test_codex_legacy.py
git diff --check
```

| Run | Observed result |
| --- | --- |
| Baseline offline | 299 tests, 17.672 s, OK; network attempts 0 |
| New final regressions, after fixture cleanup | 19 tests, 1.824 s, OK; no resource warnings |
| All adapter/config/checkpoint tests | 78 tests, 6.368 s, OK |
| Core checkpoint tests | 32 tests, 0.639 s, OK; includes actual process-kill boundaries and concurrency |
| Complete final offline, after fixture cleanup | **318 tests, 19.714 s, OK; network attempts 0; no resource warnings** |
| Historical verification / comparison | Exit 0 / identical |
| Syntax / whitespace | Exit 0 / exit 0 |

Historical verification preserved P2A, P2B, P2D-O, P2D-W and P2E-0 registrations and stored outputs. Both P2B runs independently rescore their original 128 rows with five verified files and 256 timing samples each. Both four-case P2D-O smokes retain their original results. No workload was regenerated, re-frozen or evaluated anew. Local receipts are required to reverify stored outputs; a checkout alone does not contain those ignored artifacts.

The existing project MCP configuration was parsed and its root/launcher checked. Actual fresh STDIO server calls returned healthy `memory_status`, current active records and superseded `p3b-checkpoint-policy-v3` history. Before editing, task `p3b-final-config-repair` resumed checkpoint `p3b-final-config-repair-post-commit`, generation **2**, with tracked-state verification. After the source edit, status and retrieval/history responses remained exactly equal, while resume correctly returned **`StaleCheckpoint`**. The stored checkpoint describes the preceding tracked revision; it was not bypassed or replaced to make this check succeed. Fresh valid-v1 success under the new code is established separately in disposable Git and non-Git stores.

Real database logical SHA-256 (complete SQL dump) remains equal to preflight; all seven checkpoint records/generations remain unchanged. Live config SHA-256 remains `484928a85885f5b0910a4fbe4aae53795823375406279734270720a321cca1c1`. No memory write is needed for acceptance, and no real-project checkpoint generation is advanced for testing. After commit, the prior checkpoint will remain stale until explicitly reviewed reconciliation is separately performed.

## Safety, overhead and disposition

No extra database operation or state serialization was added; classification performs bounded top-level membership/type checks after native integrity validation. Strict v1 decoding, payload-free diagnostics, fingerprint checks, record eligibility and transaction boundaries remain. Untracked/ignored files and atomic filesystem snapshots remain outside the existing tracked-state contract. Process-kill evidence does not establish power-loss durability.

Local diagnostics used 20 successful STDIO resumes per state type in a disposable non-Git store: legacy median **10.259 ms**, nearest-rank p95 **10.967 ms**, 841 returned JSON bytes; v1 median **10.169 ms**, p95 **10.925 ms**, 962 bytes. A five-repeat/100,000-call timing probe compared old membership predicate with new classifier: median **13.49 → 53.85 ns** for the legacy object and **13.63 → 27.77 ns** for v1. These small local timing samples include interpreter/client effects; they are not a comparative performance study or cost-reduction claim. No additional model/API calls were made for verification; model-based integration was unnecessary.

Changed files are only adapter `__init__.py`, new `tests/test_codex_legacy.py`, and this report. The explicit latest staging scope supersedes the general README publication workflow for this repair. Existing status documents and research reports are retained as historical evidence. No credentials, raw session data or databases enter the commit. Ignored evidence includes original/after behavior, red/green logs, real-project checks, environment/inventory and timing samples; hashes identify bytes, not independent review.

Structural review checked five local report links, Markdown fences, whitespace/newlines, the exact new-file inventory and a narrow credential-literal scan (not a complete secret detector). Ignore checks cover the real config/database and private evidence. **143/144 original tracked files remain byte-identical**; removing the classifier and restoring the single branch predicate reproduces the entire initial adapter source exactly. All original tests, compatibility helper, runtime and historical research files are unchanged.

All A–N gates pass for the stated supported domain; universal legacy intent recovery remains impossible without additional provenance. Next action: review this bounded compatibility contract before any further integration work. Source-grounded reconciliation is required before continuing an old real-project checkpoint at a new revision; arbitrary reinterpretation of reserved legacy shapes is not authorized. One reviewed local commit follows, with its SHA and final status returned separately. Stop after this repair; no P3C, push or deployment.
