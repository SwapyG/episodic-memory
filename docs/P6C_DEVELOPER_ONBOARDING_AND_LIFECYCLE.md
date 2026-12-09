# P6C — developer onboarding and lifecycle

## Acceptance contract recorded before implementation

For both retained-source and locally installed wheel modes, use a fresh,
owner-controlled synthetic Git project; validate prerequisites and interpreter
identity, initialize its store/config, discover seven tools, and verify reviewed
recording, retrieval, provenance, supersession, checkpoint, shutdown, restart
and continuation. Exercise stale tracked-state refusal, absent checkpoint,
generation conflict, invalid arguments, bounded inventory and miss guidance.
Keep original stores, configuration and frozen oracles untouched. The source
reset script is separately tested only against disposable fixtures; installed
retirement support must be established rather than assumed.

A passing test establishes behavior only in the tested local environment.
Document any unavailable checks instead of implying broader support or an
authenticated developer-alpha launch. Source references and active records
remain assertions; checkpoint resume does not restore files.

## Outcome and tested scope

**PARTIAL PASS — SPECIFIED LIFECYCLE VERIFICATION GAPS REMAIN.** Both modes
completed the same synthetic lifecycle locally; some requested negative paths
were covered by prior regression tests rather than independently exercised in
both installed and source modes, and missing/invalid launcher startup plus
unexpected server termination were not separately reproduced by the new
harness. Installed-only retirement has no supported packaged CLI. These gaps
are not evidence of an operational failure.

| Stage | Source checkout | Installed wheel |
| --- | --- | --- |
| Fresh environment and setup | Fresh no-pip venv and source script, configured from /private/tmp; pass | Fresh venv, local wheel installed with no index/deps; configured from /private/tmp; pass |
| Configuration | Exact venv interpreter and source launcher selected; repeated configuration rejected and bytes unchanged | Exact venv interpreter and module launcher selected; duplicate rejected and bytes unchanged |
| Seven tools and health | Actual configured subprocess, seven names and health pass | Same |
| Reviewed records and history | Requirement, revision, observation, exact replay and changed-ID conflict; superseded exact inspection and literal search pass | Same |
| Context/inventory | Empty guidance and bounded inventory pass | Same |
| Checkpoint | Missing checkpoint and generation conflict rejected; active ID saved, resumed after process exit, changed tracked source refused as stale | Same |
| Idle lease and retirement | Live server caused reset preview to return StorageBusy; after EOF, preview, invalid token refusal and exact synthetic-fixture reset succeeded | Same source reset script against the disposable installed-mode project; no installed-only reset CLI claimed |

The harness uses Git-initialized disposable projects, closes its server stdin
and waits for process exit. Its automated extraction of the reset token is
limited to the exact synthetic fixture, not a recommended owner workflow.
The source reset script is separate from MCP; `episodic_memory_codex.reset`
in the wheel has no established installed CLI. Never treat supersession as
physical deletion or reset as secure erasure.

The source run used a fresh stdlib venv; installed mode used a fresh venv and
the previously verified local wheel. An isolated import probe run from
`/private/tmp` showed the installed adapter under that venv's site-packages,
Python 3.14.5, SQLite 3.53.4 and working FTS5; tested POSIX locking/path
facilities were present. Project setup ran from outside the source checkout.
The wheel and sdist hashes remained respectively
`2139f6129d48cf3edd6bd54945fe8333fc26139b318a41ec4e1c4a65c46533a9`
and `9f9fcaf0a8ecde3404cc93f59cd526e4acc2c24550b3f67a135acc73d4b0cc49`.
No runtime code changed, so no rebuild was needed.

The [operator guide](PRIVATE_ALPHA_OPERATOR_GUIDE.md) contains the actual
source and installed setup patterns, discovery, record/search, supersession,
inspection, checkpoint, shutdown, recovery and source-only retirement details.
P6C corrected contradictory source-only installation/launcher wording and
the [README](../README.md) packaging status. No new lifecycle defect or runtime
correction was established. The initial FTS capability probe accidentally used
the same identifier for the table and column and failed; a corrected probe
using separate names passed. This was a diagnostic error, not an FTS defect.

## Verification

- Baseline `PYTHONPATH=src python3 tests/run_offline.py`: 460 passed,
  28.403 s, zero in-process network audit attempts.
- `PYTHONPATH=src:tests .local/p6c-verification/source-venv/bin/python -m unittest -v test_p6c_lifecycle`:
  one passed, 0.777 s.
- `P6C_INSTALLED_PY="$PWD/.local/p6c-verification/installed-venv/bin/python" PYTHONPATH=src:tests python3 -m unittest -v test_p6c_lifecycle`:
  one passed, 0.806 s.
- `PYTHONPATH=src:tests python3 -m unittest -v test_p6c_lifecycle test_codex_installed_launcher test_codex_reset test_codex_checkpoint_acceptance`:
  29 passed, 3.262 s. Existing reset tests cover stale confirmations, unsafe
  paths, sidecars, foreign projects and partial-failure reports.
- Final `PYTHONPATH=src python3 tests/run_offline.py`: 461 passed, 27.945 s,
  zero in-process network audit attempts. The audit hook does not establish
  OS-level network isolation of every child.

## Remaining limits and next authorization

SQLite is not encrypted; client transcripts and backups may retain data.
Active records, HEAD matches and source labels do not authenticate truth or
semantic freshness. Empty retrieval does not establish absence. Leases
coordinate participating processes, not all filesystem or client activity.
No authenticated client-wide confinement, power-loss guarantee, independent
upstream dependency provenance, comprehensive archive privacy, scientific
memory effectiveness or production readiness was established. Linux, Windows,
other Python/SQLite builds and network filesystems were not tested. The wheel
includes research Python packages; any change to package inclusion requires a
separate owner decision. A supervised developer alpha still requires explicit
project/data scope, operator authorization, privacy boundaries and resource
limits; P6C does not launch one.
