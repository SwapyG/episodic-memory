# P6C — execution receipt

Starting branch `research/episodic-memory-p2e`, HEAD
`4c894b607fac8daa2617a96ae2dadcf04edec712`. Existing uncommitted owner,
P6A and P6B-R changes were preserved. The interrupted preceding turn sent only
a progress message; no tool command was run in that interrupted turn.

Created `tests/test_p6c_lifecycle.py`, this receipt and
`docs/P6C_DEVELOPER_ONBOARDING_AND_LIFECYCLE.md`. Updated
`docs/PRIVATE_ALPHA_OPERATOR_GUIDE.md` and `README.md` for correct source vs
installed instructions and current packaging status. No runtime implementation,
wheel, sdist or frozen oracle was changed.

Exact regression and focused commands, outputs, times and artifact hashes are
in the [lifecycle report](P6C_DEVELOPER_ONBOARDING_AND_LIFECYCLE.md). The
source venv was created with `python3 -m venv --without-pip
.local/p6c-verification/source-venv`; the installed venv with `python3 -m venv
.local/p6c-verification/installed-venv`, followed by its pip `--isolated
install --no-index --no-deps` of the pre-existing local P6B-R wheel.
Both venvs remain under ignored `.local/p6c-verification/`; test projects
were temporary and cleaned up by their owning tests. No original store or
configuration was intentionally accessed. An in-process socket audit was used
for the full suite; it does not prove all child processes were network-isolated.

The first isolated FTS probe returned `sqlite3.OperationalError: vtable
constructor failed: t` because table and column were both named t. A corrected
in-memory probe with table probe and column body passed. Pip reported its cache
disabled for ownership/writability, but offline wheel installation succeeded.
No permission escalation, download, paid service, authenticated session,
external publication or additional direct expenditure occurred: AUD $0.
The final comparison of 202 starting Git-visible nonignored files found only
the authorized README and operator-guide edits, plus the three new files above;
HEAD stayed unchanged. `git diff --check` and relative-link checks passed.
Ignored original data and filesystem metadata are outside that scope.
