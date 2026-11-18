# P1A storage foundation report

Date: 2026-11-17 (Australia/Perth). **P1A gate: PASS in the observed local environment. READY for separately authorized P1B work.** P1B has not begun. This is scoped implementation evidence, not a general correctness, durability, performance, or scientific-success claim.

## Files created and modified

Created:

- `.gitignore`, `pyproject.toml`.
- `src/episodic_memory/__init__.py`, `_database.py`, `errors.py`, `store.py`, `types.py`, `py.typed`.
- `tests/support.py`, `test_foundation.py`, `test_transactions.py`, `test_offline.py`, `run_offline.py`.
- This report, `docs/P1A_REPORT.md`.

Modified: `AGENTS.md`, `README.md`, `docs/ARCHITECTURE.md`, `docs/REQUIREMENTS.md`, `docs/IMPLEMENTATION_ROADMAP.md`, `docs/THREAT_AND_FAILURE_MODEL.md`. Updates record authorization, implemented scope, API details, schema additions, and evidence boundaries. Other prior documents and the unrelated `.DS_Store` were preserved. No commit, release or deployment was created; the repository's files remain untracked from its initial no-commit state.

## Implemented features and decisions

The standard `src/` package exposes typed immutable input/output values and a thread-confined Store with project creation, episode creation, atomic event ingestion, exact paged source readback, and close/context-manager operations. The runtime uses Python's standard library only. There is no production FTS index, typed-memory record, extraction, compression, context assembly, checkpoint, agent adapter, telemetry or network client.

API/database/event format version is 1; package version is 0.1.0. The database has only projects, episodes and events plus SQLite's constraint indexes. Composite keys/FKs enforce project ownership. Canonical schema DDL, application ID and version are checked before persistent journal settings and again under the initialization lock. Unsupported or foreign structures are rejected rather than migrated or adopted.

All mutations use explicit BEGIN IMMEDIATE / COMMIT / ROLLBACK with Python sqlite3 implicit transactions disabled. Connections enable and read back foreign_keys, WAL, synchronous=FULL and busy_timeout. Independent writers serialize allocation of per-episode sequences; expected-sequence comparisons reject stale new writes. Replayed caller fields are compared exactly, including nulls, and return original events. No automatic retry occurs.

Defaults observed: max_event_bytes=65536, max_batch_events=100, busy_timeout_ms=3000. Values can be lowered within documented ranges; malformed values and unknown mapping keys fail before opening writable state. Source readback has an explicit 1..100 page limit. P1B/C configuration is not implemented as unused fields.

The authorization explicitly adds event schema_version and SHA-256 payload_hash. SHA-256 uses exact accepted UTF-8 bytes without normalization; it is checked on source read/replay. No hash alone decides idempotency. Source observation time is optional; ingestion time is runtime UTC with six fractional digits; sequence numbers establish order. UUID4 hex event IDs are stored once and reused on replay; collision produces failure, not overwrite.

## A01–A08 executed-test matrix

The named classes contain the executed `test_*` methods; subtest boundary cases are additional cases within these method counts. All tests use synthetic data and isolated temporary databases inside the repository, removed afterwards.

| Acceptance ID | Executed class / file | Methods passed | Evidence |
| --- | --- | --- | --- |
| A01 | `A01Capabilities`, [test_foundation.py](../tests/test_foundation.py) | 3 | Actual FTS create/insert/MATCH; simulated missing FTS and unsupported Python reject before application DB creation. |
| A02 | `A02Schema`, [test_foundation.py](../tests/test_foundation.py) | 7 | Initialize/reopen; API/version/app-ID rejection; foreign DB unchanged; missing constraint/extra column/trigger rejection; rollback of injected initialization failure; simulated unavailable FK capability; foreign `sqliteXprivate` regression. |
| A03 | `A03Ownership`, [test_foundation.py](../tests/test_foundation.py) | 4 | Scoped project/episode identity, identifier boundaries, cross-project failures, separate sequences, direct SQL FK/CHECK enforcement. |
| A04 | `A04Limits`, [test_foundation.py](../tests/test_foundation.py) | 6 | Exact Unicode/negation/hash/timestamps; payload/batch/metadata boundaries; invalid last item leaves no write; configurable lower ceilings/invalid configs; bounded source paging/closed-store errors. |
| A05 | `A05Idempotency`, [test_transactions.py](../tests/test_transactions.py) | 3 | Full/partial replay after later writes and reopen; all mutable caller-field conflicts; duplicate batch keys; mixed replay/new request ordering and atomicity. |
| A06 | `A06Transactions`, [test_transactions.py](../tests/test_transactions.py) | 5 | Expected-sequence conflicts; two independent process writers with/without sequence preconditions; injected interrupt rollback/no gap; event-ID collision rollback; real process kills before and after event COMMIT with stable retry. |
| A07 | `A07Failures`, [test_transactions.py](../tests/test_transactions.py) | 7 | Real lock contention; connection setting readback; real SQLITE_FULL via page limit; injected FULL/IOERR/COMMIT/rollback failures; invalid DB/header and hash/FK corruption; local-path restrictions. |
| A08 | `A08Offline`, [test_offline.py](../tests/test_offline.py) | 4 | Socket-audited fresh-process import/write/read; no payload in captured output/error trace; standard-library runtime import audit and metadata; Git ignore rules; absence of P1B+ API. |

Final implementation suite: **39 tests passed, 0 failures, 0 errors, 0 skipped; network audit attempts: 0.** Measured runner summary: `Ran 39 tests in 0.328s`. This elapsed time is a test-run observation, not a benchmark. Earlier runs: the initial 36-test run had one fixture-isolation failure in lock-timeout testing; isolating its episodes fixed the fixture without relaxing assertions. The 36-test and 38-test follow-ups passed; schema-prefix regression brought the final suite to 39.

Observed environment: Python 3.14.5, linked SQLite 3.53.4, Darwin 27.0.0 arm64. SQLite integrity checks returned `ok` and foreign_key_check returned no rows in the corresponding tests. Tests simulate an older interpreter; they do not establish real Python 3.12/3.13 compatibility.

## Exact verification commands and outputs

Run from `/Users/swapy/Developer/episodic-memory`. No packages were installed. The offline runner denies/counts Python socket audit events; child database workers install their own denial hooks. This is not an OS-wide network sandbox.

```sh
PYTHONPATH=src python3 tests/run_offline.py
python3 -m compileall -q src tests
PYTHONPATH=src python3 -c "import episodic_memory as m; from episodic_memory._database import capabilities; print('package', m.__version__); print('Python/SQLite', capabilities()); print('config', m.Config()); print('source import OK')"
python3 -c "import platform; print(platform.system(), platform.release(), platform.machine())"
git diff --check
git status --short --untracked-files=all
```

Observed: test summary above; compilation exit 0 with no output; source import prints package 0.1.0, Python/SQLite ('3.14.5', '3.53.4'), Config(max_event_bytes=65536, max_batch_events=100, busy_timeout_ms=3000), and `source import OK`; platform command prints `Darwin 27.0.0 arm64`. Git diff check exits 0. Git status lists untracked documentation, package, tests and configuration, excluding generated database/cache files and `.DS_Store`.

Because there is no tracked baseline, normal git diff is empty. Complete new source/tests/configuration were read for review; the supplementary check below treats each file as a new-file diff and checks all text directly. Prior-document changes were reviewed against their initially inspected contents. There is no implied Git commit baseline.

## Security and data-integrity review

- Fixed a schema-check issue found in review: LIKE's underscore wildcard could have hidden `sqliteXprivate`. GLOB now excludes only SQLite's literal reserved prefix; a regression asserts foreign-file bytes remain unchanged.
- SQL values use placeholders. PRAGMA interpolation is restricted to validated integers or fixed constants. No raw-SQL public interface is provided.
- Ownership and idempotency are checked inside the same transaction as new sequence allocation and insertion. Failed writes are never reported as successful. Uncertain responses can mean a full transaction committed; replay keys resolve that case.
- Rollback catches interruption as well as ordinary errors. If rollback itself fails, the connection closes; callers must reopen. No silent repair, migration, or overwrite of canonical events occurs.
- Exceptions contain fixed diagnostics without caller text or raw SQLite messages. The library emits no logs. Caller-provided content is stored verbatim, so redaction remains a caller responsibility; no blanket secret-detection claim is made.
- File paths reject URIs, in-memory storage, visible symlinks, invalid sidecars and non-file targets. The caller must provide a trusted local filesystem and directory. These checks are not protection against hostile filesystem races or a disguised network mount.
- No third-party runtime imports, disabled tests, model/service integration, installed packages, UI, release or deployment were added. Generated DB/WAL/SHM, environments, credentials and build/cache artifacts are ignored.

## Limitations and unresolved issues

Only one OS/interpreter/SQLite combination has been exercised. WAL/FULL readback and synchronized process kills are not power-loss, device-cache, OS-crash, or all-filesystem durability evidence. Network filesystems are unsupported and cannot be detected portably from every local-looking path. Concurrent schema replacement/migration or hostile local database writers are outside this contract.

Append-only is enforced by the public API, not by tamper-proof storage: direct SQL by the local owner can alter rows. Hashes cover payload bytes only and are checked on returned/replayed events; a hash and payload can both be changed. Structural checks cannot establish semantic truth or detect every corruption. Opening quick_check/foreign_key_check has work proportional to the database; no lifetime storage quota or hard query deadline is claimed.

Some FULL/IOERR/rollback conditions are injected exceptions around real SQL boundaries. The page-limit test obtains a real SQLite FULL response without exhausting the host disk. The process-kill tests kill an event writer at synchronized pre/post-COMMIT boundaries; they do not implement or validate P1D checkpoints.

The setuptools build backend is declared but absent locally. No wheel build or installation was attempted; source import, package metadata and offline execution were verified. No dependency was installed merely to build an artifact. A release license and broad supported-environment matrix remain undecided. These do not block source-level P1B development but do block release-readiness claims.

## Specification additions and clarifications

- Explicit event schema_version and payload_hash supersede the older design's omission because the latest user authorization requires them. Schema version remains 1 because no previous runtime/database schema existed; no migration was needed.
- AppendResult.last_sequence is the batch's maximum returned sequence rather than a changing live head. This resolves the ambiguous original wording while satisfying stable replay; live heads still govern expected-sequence checks.
- Canonical DDL matching is intentionally stricter than accepting semantically equivalent foreign schemas. No user-created database is implicitly adopted.
- Bounded source-row readback is included to make storage independently usable/testable; it is not lexical retrieval or a later-phase engine feature.
- No remaining scope deviation requires approval. Build/install and cross-platform limitations are disclosed rather than claimed verified.

P1A is complete within this evidence boundary. Recommendation: **READY for P1B only after separate authorization. Stop here.**

## Supplementary repository check command

Final observed output: `PASS: 24 reviewed text files; 39 local Markdown links; whitespace/diff/fences; narrow secret-pattern scan; no leftover named test directories`. The scan checks a few credential patterns, not all possible secrets. The check was corrected to accept git's normal new-file diff exit status 1 only when both diagnostic streams are empty; it then identified a trailing blank EOF line in the already-edited roadmap, which was removed.

```sh
python3 - <<'PY'
from pathlib import Path
import re
import subprocess
files = subprocess.check_output(['git', 'ls-files', '--cached', '--others', '--exclude-standard'], text=True).splitlines()
links = 0
for name in files:
    p = Path(name)
    if p.suffix not in {'.py', '.md', '.toml', '.typed'} and name != '.gitignore':
        raise AssertionError(('unexpected review file', name))
    s = p.read_text(encoding='utf-8')
    assert not s or s.endswith('\n'), name
    assert all(line == line.rstrip() for line in s.splitlines()), name
    result = subprocess.run(['git', 'diff', '--no-index', '--check', '/dev/null', name], capture_output=True, text=True)
    assert result.returncode in (0, 1) and not result.stdout and not result.stderr, (name, result.stdout, result.stderr)
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}', s), name
    if p.suffix == '.md':
        assert len(re.findall(r'^```', s, re.M)) % 2 == 0, name
        for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)', s):
            if '://' not in target:
                assert (p.parent / target.split('#')[0]).is_file(), (name, target)
                links += 1
assert not list(Path('.').glob('.p1a-test-*')), 'temporary test directory remained'
print(f'PASS: {len(files)} reviewed text files; {links} local Markdown links; whitespace/diff/fences; narrow secret-pattern scan; no leftover named test directories')
PY
```
