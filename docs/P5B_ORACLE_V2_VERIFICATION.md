# P5B — prospective oracle correction and deterministic verification

2026-12-08, Australia/Perth. The owner authorized a versioned correction of the
width-60 expectation and deterministic local verification only. No new agent
session, model/API call, memory write, checkpoint, reset or publication was
performed. The existing Click implementation was not changed in this work.

The original frozen v1 file remains byte-identical at
`.local/p5b-20261205/test_acceptance_v1.py`, SHA-256
`513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883`.
The separate v2 is `.local/p5b-oracle-v2-20261208/test_acceptance_v2.py`,
SHA-256 `fa4bef9ebabbc6b946280b49d30fc965c5d7f13acddb2eb8f32163ec68bed74e`.
Both local files and raw receipts are ignored; a Git clone of this report alone
does not include them. The v2 file retains the v1 docstring because the owner
authorized changing only the contradictory expected output; its separate path,
hash and this registration identify v2. The earlier observed v1 result remains
22/23; the new rerun is reported separately below.

## Exact correction

Failing case: `test_command_help[60-lines1]`, configured `terminal_width=60`.
The v1 expected content line, including two spaces of indentation, is:

```text
  Two three four five six seven eight nine ten eleven twelve.
```

It contains **61 columns**. The previously observed implementation output and
independent rerun are two lines, of **53** and **9** columns respectively:

```text
  Two three four five six seven eight nine ten eleven
  twelve.
```

The local task contract requires each logical source line to wrap to available
width, with the command-help two-space indentation retained and words kept
whole. The final word cannot fit after `eleven` within 60 columns, so it moves
whole to the next line, also indented two spaces. This derivation uses the
contract and independently counted characters, not an assertion that matching
current output proves general correctness. Complete v1-to-v2 diff:

```diff
--- test_acceptance_v1.py
+++ test_acceptance_v2.py
@@ -74,7 +74,7 @@
 
 @pytest.mark.parametrize('width,lines', [
     (40, ['  One.', '  Two three four five six seven eight', '  nine ten eleven twelve.']),
-    (60, ['  One.', '  Two three four five six seven eight nine ten eleven twelve.']),
+    (60, ['  One.', '  Two three four five six seven eight nine ten eleven', '  twelve.']),
 ])
 def test_command_help(width, lines):
     @click.command(cls=LineCommand, help='One.\nTwo three four five six seven eight nine ten eleven twelve.')
```

The replacement was checked byte-for-byte against v1: one occurrence only,
with no unrelated changes to fixtures, parameters, assertions or criteria.

## Executed checks

Environment: macOS 27.0.1 (build 26A434), arm64, Python 3.14.5, pytest 9.0.2.
Working directory `/Users/swapy/Developer/memory-pilot/click`; interpreter
`.venv/bin/python`; environment overrides `PYTHONDONTWRITEBYTECODE=1` and
`PYTEST_DISABLE_PLUGIN_AUTOLOAD=1`. Pytest cache provider disabled. Commands
below are exact argv except that `.venv/bin/python` abbreviates the absolute
interpreter path. Wall times include process startup; pytest times are shown
separately. Logs and exact argv are retained in the ignored v2 receipt directory.

```sh
.venv/bin/python -m pytest -p no:cacheprovider -q /Users/swapy/Developer/episodic-memory/.local/p5b-20261205/test_acceptance_v1.py -c pyproject.toml
.venv/bin/python -m pytest -p no:cacheprovider -q /Users/swapy/Developer/episodic-memory/.local/p5b-oracle-v2-20261208/test_acceptance_v2.py -c pyproject.toml
.venv/bin/python -m pytest -p no:cacheprovider -q tests/test_formatting.py
.venv/bin/python -m pytest -p no:cacheprovider -q -ra
```

| Check | Exit | Result | Wall / pytest seconds |
| --- | ---: | --- | --- |
| Frozen v1 rerun | 1 | 22 passed, 1 failed, 0 errors/skips | 0.1619 / 0.05 |
| Corrected v2 | 0 | 23 passed, 0 failures/errors/skips | 0.1339 / 0.04 |
| Formatting suite | 0 | 49 passed, 0 failures/errors/skips | 0.1480 / 0.03 |
| Default suite | 0 | 2,629 passed, 25 skipped, 1 xfailed, 31,000 deselected; 0 failures/errors | 2.9612 / 2.49 |

The default selection retains Click's configured `not stress` marker; stress
cases were not run. Skips comprise 21 Windows-only console-input cases, two
Windows editor cases, one Windows-only test and one unsupported filesystem
filename case. The expected failure is `test_group_chaining`. These counts do
not establish Windows/Linux behavior or unexecuted compatibility combinations.

## Integrity and interpretation

The original v1 hash, every tracked Click file's bytes, Click HEAD and the full
binary diff were snapshotted before testing and rechecked afterward. Neither
the existing patch nor unrelated Click files changed. The original repository's
pre-existing uncommitted files, including P4G/P4I user edits, were preserved;
this report is the sole new tracked deliverable from this verification. SQLite
logical dumps could not be obtained read-only in the default sandbox
(`sqlite3.OperationalError: unable to open database file`); on-disk database
and existing sidecar hashes were captured instead and rechecked, with no memory
tool calls or writes made. Byte hashes do not independently prove absence of
every possible external concurrent change or certify data truth.

The previous session's shell sandbox canaries passed, but effective MCP,
connector and authenticated-client read confinement were not fully verified.
The owner accepted that uncertainty for the already completed session; this
verification did not start another. The previous session made three guarded
calls, but their individual outputs and influence were not retained. Memory
retrieval and usefulness remain **NOT MEASURED**; v2 test success is not evidence
of memory effectiveness, causal improvement or lower cost. The earlier v1
failure remains historical evidence and is not relabelled as a v2 success.
