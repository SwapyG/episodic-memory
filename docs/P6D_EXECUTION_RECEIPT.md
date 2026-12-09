# P6D — execution receipt

Starting research branch `research/episodic-memory-p2e`, HEAD
`4c894b607fac8daa2617a96ae2dadcf04edec712`. The pre-existing dirty worktree
was preserved. The separate synthetic practice Git fixture has its own commit;
no commit was made to the research repository.

Commands and observed results:

- `PYTHONPATH=src python3 tests/run_offline.py`: baseline 461 passed in
  27.103 s; final 463 passed in 27.638 s; zero in-process network audit attempts.
- `PYTHONPATH=src:tests python3 -m unittest -v test_p6d_operational`:
  two passed in 0.452 s.
- `P6D_INSTALLED_PY="$PWD/.local/p6d-private-alpha/python/bin/python" PYTHONPATH=src:tests python3 -m unittest -v test_p6d_operational`:
  two passed in 0.452 s.
- `python3 -m venv .local/p6d-private-alpha/python`, then its pip
  `--isolated install --no-index --no-deps` of the existing P6B-R wheel:
  exit 0; pip warned that its cache was disabled for ownership/writability.
- `python3 .local/p6d-private-alpha/prepare.py`: exit 0; initialized only the
  new synthetic project, project-local configuration and store, verified MCP,
  and wrote its ignored launch receipt. The owned server exited 0.
- `shasum -a 256` of the two frozen P5B oracle files matched their previously
  recorded values. No oracle was edited.

Created `tests/test_p6d_operational.py`, this receipt and
`docs/P6D_PRIVATE_ALPHA_READINESS.md`; updated README and operator guide.
The new ignored alpha directory contains the venv, synthetic project,
preparation script and receipt. Test temporary projects were cleaned up by
their owners. No original store, original client configuration, Click checkout
or private transcript was intentionally accessed; no existing server was
restarted. No new network access, paid service, model session, research-repo
commit or publication was performed. Additional direct expenditure AUD $0.
The audit hook does not prove OS-level confinement for all subprocesses.

The pre/post Git-visible nonignored inventory covered 205 original files:
only the authorized README and guide were modified, and the three new files
above were added; HEAD was unchanged. `git diff --check`, Python syntax and
relative-link checks passed. This does not cover ignored original stores, all
filesystem metadata or unobserved side effects. No authenticated client
confinement or independently verifiable runtime attestation was established.
