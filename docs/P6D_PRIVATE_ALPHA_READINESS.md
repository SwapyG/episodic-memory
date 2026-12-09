# P6D — supervised private-alpha preparation

**PARTIAL READINESS — SPECIFIED OPERATIONAL OR SAFETY BLOCKERS REMAIN.**
A synthetic local environment exists and deterministic checks pass. It is not a
live alpha, and authenticated client access to unrelated files, connectors and
tools has not been assessed. No real engineering task has been selected.

## Operational evidence

Starting research HEAD `4c894b607fac8daa2617a96ae2dadcf04edec712`;
baseline 461 offline tests passed in 27.103 s. New
`tests/test_p6d_operational.py` exercises source and installed modes:
missing interpreter and launcher fail, missing project root and store fail,
and an unrelated fixture configuration remains byte-identical. An owned
server was killed **after** a reviewed record and checkpoint had committed;
the process exited, a new server acquired the cooperative lease, integrity
status succeeded, the record was retrieved, and the checkpoint resumed.
Both modes passed two tests each in 0.452 s. This is not a pre-commit,
OS-crash, power-loss or universal durability test. Existing regression tests
cover incompatible schema, malformed requests, atomic configuration and
stale checkpoints; they were not all independently repeated in both modes.
No new runtime defect was reproduced and no runtime code was changed.

Final `PYTHONPATH=src python3 tests/run_offline.py`: 463 passed in
27.638 s, zero in-process network audit attempts. This hook does not establish
network confinement of every child. P5B frozen oracle hashes remain
`513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883`
and `fa4bef9ebabbc6b946280b49d30fc965c5d7f13acddb2eb8f32163ec68bed74e`.

## Prepared environment and identity

The isolated environment is `.local/p6d-private-alpha/`; the synthetic Git
project is its `practice-project/`, with a private project-local store and
configuration, `NOTEBOOK.md`, and synthetic requirement. Its initial Git
revision is `3f8e1826fff0d1d29c6ff5e1e2651c8024ee1f0c`. One reviewed
synthetic record was written and retrieved; no actual user project was loaded.
The interpreter is `.local/p6d-private-alpha/python/bin/python`, Python
3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64. It installed the local
`episodic-memory-runtime` 0.4.0 wheel offline with no dependencies. Wheel
SHA-256: `2139f6129d48cf3edd6bd54945fe8333fc26139b318a41ec4e1c4a65c46533a9`.
The configured arguments are `-m episodic_memory_codex.launcher serve --root
<practice-project>`. Actual status, record and search calls succeeded, seven
schemas were discovered, and the owned subprocess exited 0.

The ignored `.local/p6d-private-alpha/launch-receipt.json` records absolute
paths, project revision, interpreter, launcher, installed module, distribution,
tool names, schema digest, wheel digest and environment. It is an owner-readable
observation, **not cryptographic runtime attestation**. The wheel's upstream
dependency provenance was not independently verified.

## Boundaries and admission

| Surface | Configured / observed | Remaining uncertainty |
| --- | --- | --- |
| Project and store | Explicit synthetic root; project-scoped local store; subprocess uses its project-local MCP configuration | Same-user filesystem permissions are not a sandbox; SQLite is unencrypted and backups/client logs may retain content |
| Shell, files, patch | No shell/patch confinement configured by this project-local MCP setup | Authenticated client behavior and unrelated files are unverified |
| MCP | Seven local tools and cooperative project lease observed; process exited | Other MCP servers, independent processes and full client permission boundaries unverified |
| Connectors, browser, network | No authenticated client was started and no external request was made by this task | Effective connectors, browser permissions, network and credential exposure in a future client are unverified |
| Reset | Source-only reviewed script; no installed-only retirement CLI | Reset is not secure erasure; owner must review backups, token and exact target |

No standalone canary can certify an authenticated client's complete tool
surface. A live session requires the owner to choose the actual project and
task, approve exact data/provider exposure and client-tool permissions, set
call/time/cost/retry limits and stopping rules, and authorize the session.
Technical confinement must be demonstrated where required, or a separate
explicit prospective owner decision must name the exact scope and residual
risk; P5B's earlier exception does not authorize another session. No model
session, P5C experiment or automated telemetry is authorized here.

## Proposed owner workflow and feedback

Before work: select a genuine task and approved project, inspect current source
requirements, verify the receipt/runtime and seven tools, and approve exact
wording before recording only task-critical facts. During work: use source and
Git as ordinary controls, verify memory against sources, supersede changed
facts, and use bounded inventory/inspection when search misses; leave unknown
facts uncertain. Checkpoint only with explicit permission and reviewed current
state. On continuation, review repository changes and reconcile stale state
explicitly, then run relevant tests. No unresolved genuine coding task was
established in this phase; the synthetic requirement is not one.

Manual feedback, only with owner-approved fields: task/outcome; memory calls
observed; useful/not useful/unknown; ordinary source sufficient; current or
stale information; misses; constraint preserved; human review and maintenance
effort; failures and observation gaps. Do not capture private transcripts,
credentials, hidden reasoning or unapproved model output. Observations do not
establish comparative efficiency or statistical superiority.

## Owner-operated inspection before any separately approved session

```sh
cat /Users/swapy/Developer/episodic-memory/.local/p6d-private-alpha/launch-receipt.json
cd /Users/swapy/Developer/episodic-memory/.local/p6d-private-alpha/practice-project
/Users/swapy/Developer/episodic-memory/.local/p6d-private-alpha/python/bin/python -m episodic_memory_codex call --root "$PWD" --tool memory_status --arguments '{}'
```

These commands inspect the synthetic environment; they do not launch an
authenticated agent. Review the [operator guide](PRIVATE_ALPHA_OPERATOR_GUIDE.md)
before other operations. No software licence file or licence declaration was
identified; selection of a licence requires a separate owner decision and is
an external distribution blocker.
