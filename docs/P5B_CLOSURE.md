# P5B closure and reproducibility inventory

2026-12-08, Australia/Perth. **P5B is closed as a scoped local engineering
exercise.** The corrected local acceptance and regression checks pass; the
historical v1 oracle remains a 22/23 result. This does not establish memory
effectiveness, general correctness, production readiness or upstream approval.
The Click patch is uncommitted and has not been published.

| Evidence | Observed result | Scope |
| --- | --- | --- |
| Historical frozen v1 | 22 passed / 23, one failure | Width-60 expected line has 61 columns; v1 remains unchanged |
| Owner-authorized v2 correction | 23 passed / 23 | Only the contradictory expected output changed; prospective local correction, not historical v1 success |
| Formatting regression | 49 passed | Includes two tests added by the development session |
| Default Click regression | 2,629 passed, 25 skipped, 1 xfailed, 31,000 deselected | macOS arm64, Python 3.14.5; excluded stress tests and other platforms not verified |

The owner accepted unverified client isolation for the completed single session.
Shell canaries passed in a separately tested profile; authenticated session
MCP, connector, patch and all-tool confinement were not independently verified.
The guard counted three calls through cooperating processes and could not prove
the absence of direct bypass. Individual call names, results, source review
order and the final agent message were not retained. **Memory retrieval and its
influence on decisions are NOT MEASURED.** Three calls, passing v2 tests or
local convenience do not establish memory utility or cost savings.

## Reproducibility inventory

All hashes below are SHA-256 observed on 2026-12-08, identifying file bytes at
inspection time. `Repo` means this research checkout; `Click` means
`/Users/swapy/Developer/memory-pilot/click`. Public-source means derived from a
public repository, not that the present local file has been published. `Local`
means ignored or uncommitted; it is not available in a normal clone. Access to
local artifacts, their transfer, redaction and retention require owner approval.
Hashes do not establish authenticity, completeness, independent review or access.

| Required artifact / location | SHA-256 | Classification and independent availability |
| --- | --- | --- |
| Click upstream baseline | Git commit `08b803cf32ceb2ae6a772c62d5da42757a897d44` (Git object ID, **not SHA-256**) | Public upstream revision; availability depends on upstream retaining it |
| Exact Click patch: Repo `.local/p5b-oracle-v2-20261208/initial-click.patch` | `e6a4086658528b52798829e5c4663320e8236f6052891793c33f985deae64857` | Public-source-derived, local ignored; owner-approved access required. Current uncommitted Click diff has the same hash |
| Patched Click `src/click/formatting.py` | `bb7cd18f825248f19a992e85ad87e16adaf5282a27742adc6909ce83180e6d9b` | Public-source-derived, uncommitted local file; owner-approved access required |
| Patched Click `tests/test_formatting.py` | `59bb2dc402f6dbf7395a2e0e5bbbfbedf2a8cde6d382aa8de6dd6e890a69eabc` | Public-source-derived, uncommitted local file; owner-approved access required |
| Patched Click `docs/documentation.md` | `17cffec97fb3d75d0feebf27d910dc0a5145c73e343588292379460a4342a127` | Public-source-derived, uncommitted local file; owner-approved access required |
| Patched Click `CHANGES.md` | `22d80a2e56fbd3be53f45737eb2a9d40d8bfa95822951527bb1e5284bc4d2c06` | Public-source-derived, uncommitted local file; owner-approved access required |
| Click `pyproject.toml` | `6ea67f72bf3329db979bad96f8719435eda9b7e3d7e0619fcff346f97a7db741` | Public-source baseline file at pinned commit |
| Click `uv.lock` | `681b3248af2af0f830db6bbd66cccad36c9aca81c632b44aa4afe58ef85e57e3` | Public-source baseline file at pinned commit; does not identify all interpreter/OS binaries |
| Frozen v1: Repo `.local/p5b-20261205/test_acceptance_v1.py` | `513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883` | Local ignored; owner-approved access required |
| V1 registration: Repo `.local/p5b-20261205/acceptance-registration.json` | `8fc231174287b669637a7ac7700ae1b33bd1bb984162647a745a284d606e06a5` | Local ignored; owner-approved access required |
| Corrected v2: Repo `.local/p5b-oracle-v2-20261208/test_acceptance_v2.py` | `fa4bef9ebabbc6b946280b49d30fc965c5d7f13acddb2eb8f32163ec68bed74e` | Local ignored; owner-approved access required |
| Oracle delta: Repo `.local/p5b-oracle-v2-20261208/oracle.diff` | `d5ca38f8856ae0d9960faee6cb670728dd6994a81e6d2b64cf58fa4a6cdc7600` | Local ignored; exact delta also appears in the verification report |
| Verification receipt: Repo `.local/p5b-oracle-v2-20261208/results.json` | `d1180855796b72b8f46c53bb1ff1499748f1e9ee5d301c3ccee3c51918938c6a` | Local ignored; exact argv, exit codes and wall times; owner-approved access required |
| V1 rerun log: same directory `v1.log` | `35916444d2ed6ffab97e4f9d3a4c377839661f2f031ecc73840eeb0176d5b5ef` | Local ignored; owner-approved access required |
| V2 log: same directory `v2.log` | `1ce171b82a4488765d25787c5b3e4ffd3cfc97e8d66272e142c6b5e5da4e9fa8` | Local ignored; owner-approved access required |
| Formatting log: same directory `formatting.log` | `e632bb0f71aacc5c0956732225bb61ad226bb6a733bbc3626fab66a2660aa5f3` | Local ignored; owner-approved access required |
| Default suite log: same directory `default.log` | `7a990b5024a98c75457d1fd0d4ed66f87b9cd25b47942ce763657d9f1977d48f` | Local ignored; owner-approved access required |
| Qualification report: Repo `docs/P5B_EXTERNAL_REPOSITORY_QUALIFICATION.md` | `d9a578feec386436b6ca6e784571345380bd14700b0d685a83bf4499897f18cd` | Committed locally at `4c894b607fac8daa2617a96ae2dadcf04edec712`; remote availability not verified |
| Session report: Repo `docs/P5B_CLICK_SESSION_RESULT.md` | `6d0814bf372d72617464c38991ccf131e90d44a3de540d711527c1c1f7f3eba0` | Untracked local documentation; owner-approved access required |
| V2 verification report: Repo `docs/P5B_ORACLE_V2_VERIFICATION.md` | `aefae470ba01a28d6566a81452c2d25250fd262fdc2848e6708d794bb033a04c` | Untracked local documentation; owner-approved access required |
| Session supervisor: Repo `.local/p5b-20261205/run_authorized_session.py` | `cef7ba579d42c8db3e807bab8a4a11602622acaafa721dc24ad08d37612de4a2` | Local ignored; owner-approved access required; not a complete execution trace |
| Call guard: Repo `tools/memory_call_guard.py` | `3d1832f1c9f016373311a2d943abc522e6e0ccbc160462925738d1ac613abb7a` | Untracked local code; owner-approved access required; guard scope is limited |
| Session status: Repo `.local/p5b-20261205/authorized-session/status.json` | `14474d3208f6ec8e59b029a5e89c445213ea65180e52d7b368cc63842da0e669` | Local ignored, sanitized process/usage receipt; owner-approved access required |
| Guard counter: same directory `memory-budget` | `1121cfccd5913f0a63fec40a6ffd44ea64f9dc135c66634ba001d10bcf4302a2` | Local ignored; count only, not call content or proof of no bypass |
| Onboarding receipt: Click `.local/p5b-developer-use/onboarding.json` | `720063b7ddf99046f13e35ac5dbc7609cd8d122b433858f18c0170bfc049aad1` | Local ignored, sanitized; owner-approved access required |
| Acquisition inventory: Repo `.local/p5b-20261205/acquisition.json` | `1a8ddf08e1ac9deaf9a6341a5ce164587c9c81f3293def09ef8259583e9631af` | Local ignored; includes local path and tracked source hashes; owner-approved access required |
| Baseline log: Repo `.local/p5b-20261205/baseline.log` | `64209339ea269db382cb8a793ce2c5cb19cae800b34eeea52f4bfa36b6856229` | Local ignored; owner-approved access required |
| Baseline receipt: Repo `.local/p5b-20261205/baseline.json` | `4d053c5baef8321386eba213109aea51cbebbba0ac8f0146501e8f2005fc28ad` | Local ignored; owner-approved access required |
| Issue reproduction outputs: Repo `.local/p5b-20261205/reproduction.json` | `756483728974a3a922093a3c1c8d256481bd15a44b62d13cff7e97c44f104fba` | Local ignored; owner-approved access required |
| Reproduction script: Repo `.local/p5b-20261205/reproduce.py` | `d0ff4016b285f71c21f28ae4c252ab3d4bec5ba6ad4bcfa2ea3c58d446b1cb62` | Local ignored; owner-approved access required |
| Environment versions: Repo `.local/p5b-20261205/versions.json` | `736725856791d9ac526fbaf85418dd390fcb495f63857e8a097ce486b481534b` | Local ignored; owner-approved access required |
| Initial memory smoke: Repo `.local/p5b-20261205/memory-smoke.json` | `70ccdf3022741c8023d60a7a61f1e044b0a7035ebd2d7a8c7a101d3b24c4a5ca` | Local ignored; includes local paths/tool responses; review and owner approval required before any sharing |
| V2 verification snapshot: Repo `.local/p5b-oracle-v2-20261208/initial.json` | `f1291bc535c5d52c6976dd527ff8f57d627ca3aea2eccb99e9505884ffd303ed` | Local ignored; includes file hashes and local status; owner-approved access required |
| Onboarding execution report: Repo `docs/P5B_SUPERVISED_EXECUTION.md` | `9f4a72de350b40ecd82fba384726616f9ed11cb0274f533130a834beae28e9c1` | Untracked local documentation; owner-approved access required |
| Guard tests: Repo `tests/test_memory_call_guard.py` | `bc5acab1904a38aa35310f9e44a8d23c5bb90fd9d63f5f773406546795b0ca80` | Untracked local tests; owner-approved access required |

Additional necessary dependencies and limits:

- Python 3.14.5, SQLite 3.53.4 with FTS5, pytest 9.0.2 and macOS 27.0.1 arm64
  were observed. The installed binary/environment is local and was not fully
  content-hashed; byte-for-byte environment recreation is **not established**.
- Exact original task acceptance and reproduction details are in the
  qualification report and oracle; the v2 test file still has a v1 docstring
  because only one expected output line was authorized to change.
- The approved Click memory record and store are local, project-scoped,
  unencrypted and private. The record text/source appear in the qualification
  report, but the database is **not independently available** and is not needed
  to rerun the deterministic acceptance tests. Its current bytes are not a
  portable or authenticated session trace. No store copy is authorized here.
- Individual development-session memory responses, decision ordering and final
  message were not retained. They are **UNAVAILABLE**, not artifacts an
  independent researcher can reconstruct from the counter. Original private
  conversations, credentials and research-store data are excluded entirely.
- The v1 failure was observed during the session verification and rerun later;
  only the latter's raw log in the table is available. Do not present v2 as v1.

## Closure boundaries

The exact verification commands, timing and one-line oracle diff are in
[P5B_ORACLE_V2_VERIFICATION.md](P5B_ORACLE_V2_VERIFICATION.md); the session and
onboarding histories are in [P5B_CLICK_SESSION_RESULT.md](P5B_CLICK_SESSION_RESULT.md)
and [P5B_SUPERVISED_EXECUTION.md](P5B_SUPERVISED_EXECUTION.md). This closure is
documentation/read-only inspection, not a new model or agent trial. No P5C
execution or publication is authorized by closure.
