# P6B — offline packaging and installation verification

**BLOCKED — REQUIRED OFFLINE BUILD DEPENDENCIES UNAVAILABLE.** The source suite
passes, but no wheel or source distribution was built and no clean installed
package was verified. No public distribution or production-readiness claim follows.

## Starting identity and acceptance contract

Research branch `research/episodic-memory-p2e`, HEAD
`4c894b607fac8daa2617a96ae2dadcf04edec712`, with existing owner edits and
uncommitted P6A implementation. The intended build must include those current
bytes, not merely HEAD. Before any packaging implementation changes, the
acceptance contract was: build wheel and sdist offline; inspect archives and
wheel RECORD and privacy exclusions; install the wheel into a clean isolated
environment outside the checkout; verify import origins, seven MCP tools,
P6A opt-in guidance, error and project isolation, persistence/restart; run
focused and complete offline regression tests. Missing artifact evidence does
not pass those gates.

No implementation changes were made, so this contract was not altered after
observing a correction. P6A's optional flag is present in current source; the
existing uncommitted P6A changes remain owner work.

## Packaging contract and observed problems

- `pyproject.toml` declares distribution `episodic-memory-runtime` 0.4.0,
  Python >=3.12, zero runtime dependencies, setuptools.build_meta and
  build requirement `setuptools>=68`; it declares no optional dependencies or
  console scripts. Discovery includes packages under src; the configured
  `episodic_memory/py.typed` resource is present.
- Runtime modules include core memory and the Codex adapter; the discovery
  configuration also includes research packages. Whether all are intended for
  distribution requires an explicit decision; archive contents were not built
  and cannot be certified.
- SQLite with FTS5 is a runtime capability rather than a pip dependency. Python
  3.14.5 with SQLite 3.53.4 successfully created an in-memory FTS5 table in this
  environment. Other Python versions and platforms were not validated here.
- The source launcher `scripts/codex_memory.py` adds a checkout-relative src
  directory. The module CLI is also available from source, but
  `setup --configure` constructs a checkout-relative
  `scripts/codex_memory.py` from its module path. An installed package may not
  have that script at that path; this is a **source-inspected compatibility
  risk, not a demonstrated installed-wheel failure**. There is no declared
  installed console entry point. An independently tested installed launcher
  and configuration contract are still needed.
- No explicit sdist manifest was found. It is not established which files the
  backend would include, whether the source README contains workstation paths,
  or whether a built archive excludes all private and untracked material.
  Privacy/content acceptance therefore remains **NOT VERIFIED**. Do not build
  from the original mixed working tree without first establishing safe staged
  inputs and inspecting generated artifacts.

## Dependency and build observations

Python 3.14.5/macOS arm64 has wheel 0.47.0 and pip 26.1.1, but no importable
setuptools or build module. Python 3.12.12 and 3.13.2 also report setuptools
missing (both have wheel 0.45.1). The repository file search found no local
setuptools wheel or tarball. `python3 -m pip cache list setuptools` exited 1:
pip disabled the cache because its directory or parent was not owned/writable;
the cache was not inspected through other means. Availability in other
unapproved locations is unknown.

An explicitly no-index attempt using the declared backend:

```sh
python3 -m pip wheel --no-index --no-deps --no-build-isolation --wheel-dir /private/tmp/p6b-no-backend-check .
```

exited 2 with `BackendUnavailable: Cannot import 'setuptools.build_meta'`.
No wheel was generated. This was a prerequisite failure, not a valid content,
clean-install or isolated-runtime test. No build dependency was downloaded or
installed; the backend was not replaced or silently sourced from elsewhere.
The requirement actually declared is setuptools >=68; a specific usable local
version has not been observed.

## Verification and unresolved gates

Baseline `PYTHONPATH=src python3 tests/run_offline.py` exited 0:
458 tests in 26.320 s, network audit attempts 0. It includes source-based P6A,
seven-tool MCP subprocess, restart and frozen-registration tests. This is
source-checkout evidence, not an installed-wheel test. The in-process network
audit hook does not establish OS-level network isolation for all child processes.
After the documentation update the same command exited 0: 458 tests in
26.017 s, network audit attempts 0. The focused command
`PYTHONPATH=src:tests python3 -m unittest -v test_codex_miss_guidance` exited 0:
five tests in 0.352 s. No new packaging regression tests were created because
no packaging implementation was changed; installed-only tests remain blocked.

Wheel/sdist construction, archive inspection, RECORD verification, clean
virtual-environment installation, import isolation, installed MCP behavior,
installed persistence/restart, and installation-specific negative tests are
**BLOCKED / NOT VERIFIED**. No artifact names, hashes, sizes or clean-install
results exist to report. Frozen P5B oracle hashes observed in scope match P6A's
receipt; no oracle execution or modification occurred.

The next bounded milestone is an offline, owner-provided and locally approved
setuptools >=68 artifact or existing compliant environment, followed by a
privacy-reviewed staging/build, narrow installed-launcher repair if required,
and the frozen installation gate. No download, release, push, model session or
P5C experiment is authorized by this report.

## P6B-R continuation — 2026-12-09

**BLOCKED — REQUIRED DEPENDENCIES OR ENVIRONMENT UNAVAILABLE.** The historical
P6B result above is unchanged. Current `pyproject.toml` still declares
`setuptools>=68` and `setuptools.build_meta`; Python 3.14.5 still reports
setuptools and build missing, with wheel 0.47.0 and pip 26.1.1 available.
The earlier local-cache/other-interpreter observations remain documented above.

The authorized official-PyPI attempt was:

```sh
python3 -m pip --isolated download --index-url https://pypi.org/simple --timeout 5 --retries 0 --only-binary=:all: --no-deps --dest .local/p6b-build-verification/wheelhouse 'setuptools>=68'
```

It exited 1 with “No matching distribution found for setuptools>=68”. A
separate `curl -I --connect-timeout 5 --max-time 8
https://pypi.org/simple/setuptools/` diagnostic exited 6, “Could not resolve
host: pypi.org”. These observations do not establish package unavailability
on PyPI. No package or version was resolved, and the created ignored wheelhouse
is empty. No external transfer is confirmed. The platform restriction was not
escalated or bypassed.

For an owner-operated Terminal with ordinary network access, the minimal
authorized acquisition command is:

```sh
python3 -m pip --isolated download --index-url https://pypi.org/simple --timeout 15 --retries 0 --only-binary=:all: --no-deps --dest /Users/swapy/Developer/episodic-memory/.local/p6b-build-verification/wheelhouse 'setuptools>=68'
```

This downloads a wheel only; it does not install it. Its resolved version,
source, compatibility and SHA-256 must be verified before use. Further
build-hook dependencies, if any, are unknown and must not be silently
downloaded. Wheel/sdist generation and inspection, clean installation,
installed launcher reproduction, installed MCP operation and persistence
remain **NOT VERIFIED**. No runtime, launcher, package metadata or
historical oracle was modified.

Current source regression `PYTHONPATH=src python3 tests/run_offline.py` exited
0: 458 tests in 27.708 s and zero in-process network audit attempts. Focused
`PYTHONPATH=src:tests python3 -m unittest -v test_codex_miss_guidance` exited
0: five tests in 0.359 s. These validate source-checkout behavior only, not
an installed distribution. No model session or paid service was used.

## P6B-R resumed — 2026-12-09

**PARTIAL PASS — SPECIFIED VERIFICATION GAPS REMAIN.** The owner supplied a
locally downloaded `setuptools-84.2.1-py3-none-any.whl`, SHA-256
`ca140b45d5325a9478f880e351484f62fef15f336462e449ca0c03c873d589c2`.
Its archive CRC check passed; metadata identifies setuptools 84.2.1,
Requires-Python >=3.10 and py3-none-any. The stated acquisition was the
owner-operated official-PyPI command above; independent comparison against
PyPI's hash or a signed provenance statement was **not possible** in this
network-restricted process. The digest identifies bytes, not authenticity.
The prior blocked result remains historical.

Installed only into a disposable build venv with pip --isolated --no-index
--no-deps. The setuptools build-wheel and build-sdist hooks each reported no
additional requirements. A staging directory contained current src (43 files
before the launcher addition), current pyproject and README, plus a synthetic
private canary; it did not copy .local research content or original databases.
The P6A adapter was included. Direct build_meta wheel and sdist operations ran
offline, respectively 0.041 s and 0.033 s after the launcher fix:

| Artifact under `.local/p6b-build-verification/dist-final/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `episodic_memory_runtime-0.4.0-py3-none-any.whl` | 108781 | `2139f6129d48cf3edd6bd54945fe8333fc26139b318a41ec4e1c4a65c46533a9` |
| `episodic_memory_runtime-0.4.0.tar.gz` | 97390 | `9f9fcaf0a8ecde3404cc93f59cd526e4acc2c24550b3f67a135acc73d4b0cc49` |

Wheel CRC and all RECORD hashes/sizes passed; 48 entries include the typed
marker, MCP module and opt-in guidance. The 62-entry sdist passed safe-path,
link, canary and selected sensitive-name/path checks. Neither archive contained
the synthetic canary or tested absolute workstation path string. This bounded
check is not comprehensive secret detection; the source README and research
Python packages are included by current metadata, not a minimal runtime-only
distribution. No private documents or database files were staged. A wheel was
built from the sdist in 0.046 s, SHA-256
`4de411c862893ab8140714c0a4e7a664ed26bdf5e0a5fc8f60821572a43fe9db`;
byte-for-byte reproducibility was not established.

The initial installed wheel reproduced the suspected defect: `setup
--configure` exited 0 while configuring a nonexistent site-packages-adjacent
source launcher. The adapter now uses the original script where available and
otherwise configures `-m episodic_memory_codex.launcher`, which invokes the
same lifetime lease wrapper. Two focused tests cover source/module configuration
and module server startup. A fresh no-system-site-packages venv installed the
final wheel offline; `pip check` reported no broken requirements. Import
probing from /private/tmp with PYTHONPATH removed resolved the adapter to the
venv site-packages, not staged source.

The configured installed server initialized and discovered seven tools;
verified P6A boolean option, exact search, empty guidance, typed errors, denied
project override, superseded inspection, filtered inventory continuation,
response sizes and persistent state after process restart on a synthetic
disposable project. A separate synthetic foreign-project record in the same
store was excluded from search and rejected by exact inspection. No
authenticated client or model was used.

Focused `PYTHONPATH=src:tests python3 -m unittest -v
test_codex_installed_launcher test_codex_miss_guidance`: seven passed in
0.387 s. Full `PYTHONPATH=src python3 tests/run_offline.py`: 460 passed in
26.540 s, zero in-process network audit attempts. `git diff --check` passed;
P5B oracle hashes match their historical values. Tests ran on macOS 27.0.1
arm64, Python 3.14.5 and SQLite 3.53.4; other platforms remain unverified.
No production readiness, security certification, independent origin
authentication, research effectiveness or universal crash guarantee is claimed.
