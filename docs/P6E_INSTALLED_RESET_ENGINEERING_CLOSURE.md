# P6E — installed reset integration and engineering closure

**PASS — INSTALLED RESET INTEGRATED AND VERIFIED LOCALLY.** This engineering
work was completed locally without a fresh authenticated agent session or a
multi-session memory evaluation. It is not evidence of memory effectiveness,
production readiness, universal crash behavior or secure erasure.

## Change and safety

The curated implementation added only a module entry point to
`episodic_memory_codex.reset`, invoking the existing `main()`. The same
small change and its tests were reviewed and integrated into the main source.
No deletion engine, MCP reset tool, retrieval or checkpoint behavior was
added or changed. The original source reset script remains supported.

Installed preview: `/path/to/venv/bin/python -m episodic_memory_codex.reset
--root /path/to/project`. Preview is non-destructive. Actual deletion requires
separate explicit owner authorization, the reviewed target-bound confirmation
and quiescence. Owners must coordinate all users; cooperative locks do not
confine uncooperative processes. Backups and external copies remain; this is
not secure erasure. No real-user confirmation is automated.

Installed tests use newly created fixture roots, never task or original stores.
They cover default preview, invalid flags, missing/wrong/stale confirmation,
missing quiescence, explicit fixture confirmation, unsafe symlink paths,
unexpected sidecars, active cooperative-server refusal, foreign-project
refusal and an unrelated retained file. Existing source reset tests cover
additional owner/path/sidecar and partial-failure cases.

## Snapshot and ResourceWarning

The six prior curated errors were caused by missing
`scripts/codex_memory_demo.py`. The reviewed main source was copied into the
curated snapshot with matching SHA-256
`e915dc0d18fbaf8a7f9348a0ef238dc560d35ba70628237e174de3afb4d9aa37`.
No test was removed or weakened. The subsequent curated run passed 73 tests
in 16.356 s.

Allocation tracing reproduced two unclosed SQLite connections in existing
test code: `tests/test_codex_adapter.py:227` and
`tests/test_codex_reset.py:99`. A SQLite connection context manager does not
close the connection; the tests now use `contextlib.closing` while retaining
the transaction context where needed. No runtime resource-handling change was
made. The traced curated rerun emitted no ResourceWarning.

## Verification

| Exact command / check | Result |
| --- | --- |
| `PYTHONPATH=src python3 tests/run_offline.py` before integration | 463 passed, 27.302 s, network audit attempts 0 |
| `PYTHONPATH=src:tests python3 -m unittest -v test_installed_reset_module test_codex_reset test_codex_installed_launcher test_codex_config test_codex_config_atomic` | 65 passed, 2.770 s |
| `PYTHONPATH=src python3 tests/run_offline.py` after integration | 469 passed, 28.178 s, network audit attempts 0 |
| `P6EA_INSTALLED_PY="$PWD/.local/p6eb-build/integrated-venv/bin/python" PYTHONPATH=src:tests python3 -m unittest -v test_installed_reset_module` | Six passed, 0.955 s, actual installed module |
| `P6C_INSTALLED_PY="$PWD/.local/p6eb-build/integrated-venv/bin/python" PYTHONPATH=src:tests python3 -m unittest -v test_p6c_lifecycle` | One passed, 0.735 s, seven-tool lifecycle and P6A guidance |
| `PYTHONTRACEMALLOC=5 PYTHONPATH=src:tests python3 -W always::ResourceWarning -m unittest discover -s tests -p 'test_*.py'` in curated snapshot | 73 passed, 16.356 s; no reproduced warning after cleanup |

The full-suite network hook is in-process and does not prove OS-level network
isolation of all children. Tests ran on macOS 27.0.1 arm64, Python 3.14.5.
Other platforms and independent dependency provenance remain unverified.

## Current integrated distribution

The artifacts below were built offline from a privacy-reviewed staged copy of
the current main source, not the earlier curated wheel. The existing approved
setuptools environment was used; no dependency download occurred. Clean
no-system-site-packages venv installation used `pip --isolated install
--no-index --no-deps`; import from /private/tmp under `-I` resolved to that
venv's site-packages.

| Artifact in `.local/p6eb-build/integrated/` | Bytes | SHA-256 |
| --- | ---: | --- |
| `episodic_memory_runtime-0.4.0-py3-none-any.whl` | 109024 | `cb75e519d7c934c6f3320028cb374df5aae3166364eb2555c59fae66c9559e3c` |
| `episodic_memory_runtime-0.4.0.tar.gz` | 97803 | `e4d6f0b81400880ed28618558265c23072d8c561608afcbc648252ceae9c62e3` |

Wheel CRC and RECORD hashes/sizes passed for 48 entries; 62 sdist entries
passed bounded path, symlink, synthetic-canary and selected private-name/path
checks. Required reset/launcher modules, `py.typed` and P6A guidance were
present. These checks are not exhaustive privacy certification, independent
artifact authentication or proof of bit-for-bit reproducibility. The packaged
research Python modules remain present under the existing package policy.

## Changes and boundaries

Main changes: `src/episodic_memory_codex/reset.py`,
`tests/test_installed_reset_module.py`, connection cleanup in
`tests/test_codex_adapter.py` and `tests/test_codex_reset.py`, README,
operator guide and this report. Curated changes remain local, including the
restored demonstration script and previously recorded task handoff.
No original store, user configuration, private transcript, external service,
model call, package publication or Git commit was used. Additional direct
expenditure: **AUD $0**. Frozen historical artifacts were not intentionally
modified. Independent review remains advisable before real-store use.
