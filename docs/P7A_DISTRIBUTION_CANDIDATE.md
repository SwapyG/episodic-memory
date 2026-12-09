# P7A — local runtime-only distribution candidate

This is a local candidate, not a published release or a change to the main
repository's package policy. The [standalone quickstart](DEVELOPER_QUICKSTART.md)
was executed model-free against the candidate. P7A's supplied task text ended
mid-deliverables list; no missing requirements are assumed.

## Package selection and identity

Starting research HEAD `4c894b607fac8daa2617a96ae2dadcf04edec712` had
existing uncommitted implementation and owner changes. The staged candidate
copies current `episodic_memory` and `episodic_memory_codex` source, including
P6A guidance and installed reset. An AST scan of absolute imports in those
packages found only those packages and standard-library modules. This is
evidence about inspected imports, not proof against every dynamic dependency.
The existing research packages `episodic_bench`, `episodic_coding`,
`episodic_necessity`, `episodic_pilot` and `episodic_trace` were excluded
from this candidate, not deleted or excluded from the main package policy.

The staged metadata declares `episodic-memory-runtime==0.4.0+p7a.1`,
Python >=3.12 and no runtime dependencies. The local version distinguishes
this build family from 0.4.0; hashes, not version alone, identify exact bytes.
The 19 Python source-file hashes and research HEAD are recorded in ignored
`.local/p7a-candidate/source-manifest.json`, SHA-256
`e1aad01e592b651dc77d941ea0a78a2c6c273fda208c674a5d23acab0ba5983b`.
The manifest does not include all non-Python metadata or authenticate source.
The main pyproject version and package discovery were not modified.

## Build and contents

Staged locally with a synthetic private canary and built offline using the
existing isolated setuptools 84.2.1 `build_meta` environment; wheel and
sdist took 0.059 s combined. No dependency was downloaded.

| Artifact in `.local/p7a-candidate/dist/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `episodic_memory_runtime-0.4.0+p7a.1-py3-none-any.whl` | 48566 | `6db0965cf499902075ce05e61e12ea3dd01869e82165042aa14a24f556fbb9ed` |
| `episodic_memory_runtime-0.4.0+p7a.1.tar.gz` | 36959 | `5a3c248f4d24b92fcaa1ce8f62bf1cac90085cc3c17a4cf4de6427b3d8024617` |

`python3 .local/p7a-candidate/inspect.py` passed: wheel CRC and RECORD
hashes/sizes across 24 entries; 33 sdist entries checked for safe paths and
links; expected runtime modules, type marker, installed launcher, reset and
P6A flag present; listed research packages, selected sensitive names/paths,
synthetic canary and tested workstation-path string absent. These are bounded
checks, not a comprehensive privacy or supply-chain audit. Independent
upstream authentication of the previously supplied build dependency remains
unverified. No bit-for-bit reproducibility is claimed.

## Installation and regression

A fresh venv at `/private/tmp/p7a-runtime-y8cv5gux/venv` installed the wheel
with `pip --isolated install --no-index --no-deps`. With `-I` and working
directory /private/tmp, both package imports resolved inside that venv and
metadata reported version 0.4.0+p7a.1; `pip check` reported no broken
requirements. No source checkout path appeared in that isolated import path.

- `P6C_INSTALLED_PY=/private/tmp/p7a-runtime-y8cv5gux/venv/bin/python PYTHONPATH=src:tests python3 -m unittest -v test_p6c_lifecycle`:
  one passed in 0.730 s, covering seven tools, records, supersession,
  checkpoint/restart and stale-state refusal.
- `P6EA_INSTALLED_PY=/private/tmp/p7a-runtime-y8cv5gux/venv/bin/python PYTHONPATH=src:tests python3 -m unittest -v test_installed_reset_module`:
  six passed in 0.963 s, including guarded fixture reset and negative cases.
- `sh .local/p7a-candidate/quickstart.sh`: exit 0; setup, actual tool
  discovery, synthetic record/search, manually revised source, supersession,
  historical inspection, checkpoint/resume and reset preview ran in fresh
  processes. The quickstart's original shell block was compared byte-for-byte
  with the executed script excluding its shebang. For repository use, the
  wheel path was later changed to an explicit `P7A_WHEEL` environment
  variable; that revised block was separately executed successfully. A first walkthrough used the term
  `retry`, observed an empty literal match for `retries`, and was revised
  before the final walkthrough to demonstrate both miss and explicit recovery.
- `PYTHONPATH=src python3 tests/run_offline.py`: 469 passed in 27.826 s;
  network audit attempts 0. The in-process audit does not establish OS-wide
  child-process isolation. Frozen P5B v1/v2 hashes matched prior records.

The source suite and installed tests used only synthetic disposable projects.
The local venv and two synthetic walkthrough directories remain under
/private/tmp for owner review. No original memory store or configuration,
authenticated agent, paid API or external transfer was used. Direct
expenditure: AUD $0.

## Owner decisions before any external distribution

1. Select and apply an appropriate software licence through a separate
   decision. No project licence file or declaration was identified; do not
   assume the candidate is already open source.
2. Decide whether to adopt the two-package runtime-only inclusion policy and
   what distribution/version naming to use. The candidate does not decide
   the main policy.
3. Review source provenance, third-party code and attribution. No third-party
   runtime dependency is declared and the inspected runtime source scan found
   no licence/copyright notices, but this is **not** a complete origin or
   attribution audit.
4. Decide supported platforms and verify them. Only the observed macOS arm64 /
   Python 3.14.5 / SQLite 3.53.4 environment has been checked here.
5. Decide acceptable privacy and security controls: SQLite is unencrypted,
   source assertions may be stale, reset is not secure erasure, and cooperative
   leases do not establish authenticated client confinement. Prior dependency
   provenance and archive checks are not comprehensive assurance.

No publication, release, deployment, Git commit or push was authorized.
The final nonignored Git-visible inventory compared 211 starting files: only
the authorized README changed and the quickstart and this report were added;
HEAD remained unchanged. Source-manifest hashes, `git diff --check` and local
relative-link checks passed. Ignored original stores, system metadata and
unobserved side effects remain outside that inventory.
