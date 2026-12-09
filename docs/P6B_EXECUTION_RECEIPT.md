# P6B — execution receipt

2026-12-08. Starting and ending research HEAD
`4c894b607fac8daa2617a96ae2dadcf04edec712`, branch
`research/episodic-memory-p2e`. Pre-existing tracked modifications and
untracked P5/P6A work were retained. No Click checkout, original memory store,
private transcripts or credentials were inspected. P6A source was not changed.

Modified: `docs/PRIVATE_ALPHA_OPERATOR_GUIDE.md`, with a P6B installation
boundary note while retaining the existing P6A changes. Created:
`docs/P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md` and this receipt.
No runtime or packaging configuration was changed.

## Operations

| Operation | Result |
| --- | --- |
| `PYTHONPATH=src python3 tests/run_offline.py` before / after | Exit 0 both times; 458 tests, 26.320 s / 26.017 s; zero in-process network audit attempts |
| `PYTHONPATH=src:tests python3 -m unittest -v test_codex_miss_guidance` | Exit 0; five tests, 0.352 s |
| `python3 -m pip cache list setuptools` | Exit 1; pip disabled cache because path or parent was not owned/writable; no escalation or retry |
| `python3 -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir /private/tmp/p6b-no-backend-check .` | Exit 2 after approximately 0.20 s; cannot import setuptools.build_meta; no artifact |
| Python 3.12/3.13/3.14 import/version probes | setuptools unavailable in all three; versions and wheel/pip availability in [report](P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md) |
| SQLite in-memory FTS5 create | Exit 0 on Python 3.14.5 / SQLite 3.53.4 |
| `git diff --check` | Exit 0 |
| `shasum -a 256 .local/p5b-20261205/test_acceptance_v1.py .local/p5b-oracle-v2-20261208/test_acceptance_v2.py` | Exit 0; hashes match prior P6A report |

Python 3.14.5, macOS 27.0.1 arm64; pip 26.1.1, wheel 0.47.0; declared
`setuptools>=68` not installed. Other locations' dependency availability is
unknown. No dependency download, installation into primary Python, paid
service or package publication occurred. The attempted build output directory
was inspected as empty and removed with `Path.rmdir()`; no broad cleanup was
performed. No venv, build artifact or installed-package process was created.
Test subprocesses returned/terminated within their test cases; this is not an
OS-wide process inventory.

The pre-change Git-visible nonignored regular-file SHA-256 inventory covered
198 files. Final comparison showed only the authorized operator-guide change
and two newly created reports; HEAD was unchanged. The relative-link check
found no missing links in those three documents. This covers tracked and
untracked files, not ignored database contents,
metadata or every possible external side effect. No original MCP server or
configuration was intentionally touched. In-process network auditing does not
prove OS-wide child-process isolation. Additional direct expenditure: AUD $0.

## P6B-R continuation — 2026-12-09

Starting HEAD remains `4c894b607fac8daa2617a96ae2dadcf04edec712`; pre-existing
P6A and owner edits were retained. The authorized official-PyPI command and
separate DNS diagnostic, their errors, the exact owner-side fallback command
and the current test results are recorded in the
[verification report](P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md).
The download exited 1 with no matching distribution; curl exited 6 because
`pypi.org` could not be resolved. Pip also warned that its cache was disabled
because the directory or parent was not owned/writable. No escalation, retry
of the denied acquisition, successful download, or package installation
occurred. The ignored wheelhouse under `.local/p6b-build-verification/`
exists and contains no wheels; no build artifacts or venvs were created.

`git diff --check` exited 0; P5B v1/v2 oracle SHA-256 values matched the P6A
report. The inventory compares tracked and nonignored untracked files only;
it does not cover ignored databases, file metadata or all subprocess network
behavior. Source regression passed 458 tests; five P6A tests passed separately.
No installed-package verification, model call, paid service, primary Python
installation, original memory/configuration access, or publication occurred.
Additional direct expenditure: AUD $0.

## P6B-R resumed — 2026-12-09

Owner supplied setuptools 84.2.1 wheel; local hash/metadata and archive checks,
not independent origin authentication, are in the verification report. All
subsequent installation/build operations used local files and no-index/no-deps.
The command `python3 -m venv .local/p6b-build-verification/build-env` created
the build venv; its pip installed the supplied wheel with `--isolated install
--no-index --no-deps`. Setuptools build_meta hooks returned empty extra
requirements. Direct `build_wheel` and `build_sdist` hooks used a sanitized
staging tree; artifact sizes and SHA-256 hashes appear in the report.

The actual initial installed configuration pointed at a nonexistent script.
Modified `src/episodic_memory_codex/__init__.py` and
`src/episodic_memory_codex/__main__.py`; added
`src/episodic_memory_codex/launcher.py` and
`tests/test_codex_installed_launcher.py`. The final wheel was installed with
pip `--isolated install --no-index --no-deps` into `install-final`.
`python3 .local/p6b-build-verification/inspect_artifacts.py` checked archive
contents and RECORD; `python3 .local/p6b-build-verification/verify_install.py`
tested the installed configured server and restart. Both exited 0. Staging,
venvs, artifacts and these local verification scripts remain under ignored
`.local/p6b-build-verification/`; disposable test projects were cleaned up.

Focused seven tests and full 460 tests passed; exact durations and constraints
are in the report. The first diagnostic accidentally resolved the venv Python
symlink to the system interpreter, causing a module-not-found error; an
absolute non-resolved venv path corrected this. A second attempt using a
symlinked system temp path failed closed with InvalidInput; a trusted
project-local disposable path worked. No original config/store or external
repository was intentionally touched. pip warned its cache was disabled due
to ownership/writability; no escalation was attempted. No paid services,
publication, push or primary-environment install occurred. AUD $0 additional
direct expenditure. Integrity checks exclude ignored original stores and do
not prove absence of unobserved side effects or all child network activity.

Compared with the P6B-R starting inventory of 200 Git-visible nonignored files,
only the three authorized documents and two adapter files changed; the launcher
and its test were added. HEAD stayed unchanged. `git diff --check` and Python
syntax checks passed. The build wheelhouse and locally generated artifacts are
ignored and therefore outside that tracked/nonignored-file comparison.
