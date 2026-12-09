# Supervised private-alpha operator guide

2026-12-03. These are proposed operating instructions, **not authorization to
launch an alpha**. The [P4I gate](P4I_INTEGRATED_DEVELOPER_READINESS_GATE.md)
qualifies supervised, single-user use with disposable or sanitized data on
the tested local macOS environment. No production support, unattended use,
shared-host isolation, legal compliance or efficiency claim is established.
P6D prepared a separate synthetic local environment; the
[readiness report](P6D_PRIVATE_ALPHA_READINESS.md) describes its receipt and
the explicit authorization and client-tool boundaries required before any
authenticated session.

## Prerequisites and installation boundary

Use a reviewed source checkout, ordinary owner-controlled local directories,
Python 3.12+ and SQLite with FTS5. Actual qualification used Python 3.14.5,
SQLite 3.53.4, macOS 27.0.1 arm64 and local Git. Other Python/SQLite versions,
Linux, Windows and network filesystems were not qualified. The adapter/reset
require POSIX directory `flock`, byte-range locks, `O_DIRECTORY`, `O_NOFOLLOW`,
`pread` and directory-relative unlink. Missing capabilities fail closed.
Reset additionally requires effective-UID ownership and no group/world write
bits on selected project/storage directories; use trusted parents too.

Both retained source and a locally installed wheel have been tested in the
specified local environment. There are no declared third-party runtime
dependencies; setuptools is build-only. The earlier failed build and later
resolution remain dated in the [P6B report](P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md).

P6B-R subsequently built and installed a local wheel on macOS arm64 with
Python 3.14.5; see the [verification report](P6B_PACKAGING_AND_INSTALLATION_VERIFICATION.md)
for artifact hashes and limitations. With an already available verified local
wheel, this is the tested installation pattern (replace paths with your own
new private disposable directories; do not overwrite existing state):

```sh
python3 -m venv /path/to/new-private-venv
/path/to/new-private-venv/bin/python -m pip --isolated install --no-index --no-deps /path/to/episodic_memory_runtime-0.4.0-py3-none-any.whl
/path/to/new-private-venv/bin/python -m episodic_memory_codex setup --root /path/to/disposable-project --configure
```

The installed configuration uses `-m episodic_memory_codex.launcher` and
holds the cooperative lifetime lease. Inspect the generated project-local
configuration before use. The wheel is local, not published, and no wider
platform support or independently verified upstream dependency provenance is
claimed. The remaining source-checkout instructions below continue to apply
to a retained source tree.

The wheel currently includes research Python packages in addition to the
runtime; a narrower distribution policy has not been approved. Archive privacy
checks were bounded, and the owner-provided build dependency's upstream
provenance was not independently verified. No package has been published.

For a new, explicitly approved disposable practice project, from the reviewed
tool checkout, set these variables in the same shell:

```sh
tool_source="$PWD"
alpha_project="$tool_source/.local/private-alpha-practice"
python3 -m venv --without-pip "$tool_source/.local/private-alpha-python"
alpha_python="$tool_source/.local/private-alpha-python/bin/python3"
mkdir -m 700 "$alpha_project"
"$alpha_python" -c 'import sys,sqlite3; c=sqlite3.connect(":memory:"); c.execute("CREATE VIRTUAL TABLE probe USING fts5(body)"); print(sys.version, sqlite3.sqlite_version)'
"$alpha_python" "$tool_source/scripts/codex_memory.py" setup --root "$alpha_project" --configure
```

Ensure `.local` already exists as an ordinary private directory; do not reuse
another person's practice directory or overwrite an existing venv. Keep
`.local/` and `.codex/` ignored in every selected project, including a separate
Git fixture. The examples never select this repository's original store.
An ordinary initialized Git repository is needed for verified tracked-state
checkpoints; non-Git continuation explicitly remains unverified. Define and
commit the practice source/notebook before taking that checkpoint.

Setup initializes schema 3 at `PROJECT/.local/episodic-memory/memory.db` and
writes project-local `.codex/config.toml` only with `--configure`. Inspect that
TOML: the interpreter, source launcher or installed module, root and cwd must
match the reviewed project and environment. No global config or credentials are needed. Project
identity is `codex:` plus SHA-256 of the absolute root path; moving a project
does not transparently move its namespace. Existing schema 1/2 stores are
not silently migrated. Repeated `--configure` rejects an existing entry for
manual review; setup without it can reopen the existing store. Setup and
config publication are not one transaction. Configuration publication has
the [P4B tested limits](P4B_CONFIG_ATOMIC_REPAIR.md).

## Start, verify and stop the correct process

Use the configured source `scripts/codex_memory.py serve --root PROJECT` or
installed `python -m episodic_memory_codex.launcher serve --root PROJECT`.
Each holds the cooperative project lease throughout the server lifetime,
including idle time. Direct `python -m episodic_memory_codex serve` and
embedded `serve` do not hold that lifetime lease. The lease does not confine
uncooperative processes or authenticated client tools.

For a model-free disposable smoke check, send actual MCP messages and EOF:

```sh
printf '%s\n' \
  '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"owner-smoke","version":"1"}}}' \
  '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' \
  '{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"memory_status","arguments":{}}}' \
  | "$alpha_python" "$tool_source/scripts/codex_memory.py" serve --root "$alpha_project"
```

Expect IDs 1/2/3 preserved, exactly the seven tools below, no `memory_reset`,
healthy schema 3 and `verification_scope` inside successful tool-data JSON.
The outer MCP content field holds a JSON string; inspect its decoded data,
not just transport success. Typed tool failure uses `isError=true`.

The public interface does **not** expose process PID or exact loaded code
revision. `serverInfo.version=1.0.0` is not a Git revision; status fingerprint
is the selected project's HEAD, not the running adapter's code version.
Keep an owner launch record of reviewed source commit, interpreter and argv.
Feature discovery is a useful check, not cryptographic runtime attestation.

Updating source does not update an imported running process. Stop the owned
server through its owning client, wait for exit, then launch afresh and repeat
discovery/status. For a directly owned STDIO subprocess, close stdin (EOF)
and wait for exit; this was verified. Do not assume a desktop client reloads
tools or closes every subprocess. P4I did not restart the original project's
older process or verify a live Codex client. Its missing scope fields are a
reason to stop and arrange an explicitly authorized restart before use.

## Seven operations and review workflow

MCP calls use `tools/call` with `name` and `arguments`. An offline one-shot
equivalent is `scripts/codex_memory.py call --root PROJECT --tool NAME
--arguments JSON`; it is not a persistent server session. Discovery schemas
are not the complete operating manual: runtime byte limits and action-specific
checkpoint fields below must also be respected. Unknown fields are rejected.

| Tool | Arguments and purpose |
| --- | --- |
| `memory_status` | `{}`; DB/retrieval health and selected project HEAD, not truth/completeness certification |
| `memory_record` | `record_id`, `kind` (`decision`, `requirement`, `observation`), `text`, `source_ref`, `reviewed=true`; optional `polarity` (`affirmed`, `negated`, `unknown`). Save only explicit reviewed content; exact same-ID replay is safe, changed content conflicts |
| `memory_supersede` | The same write fields plus predecessor `supersedes`; use a new ID. Preserves old text/source/lineage and removes old record from ordinary active retrieval |
| `memory_search` | Required `query`, optional `history_ids` (at most five known IDs), `byte_budget` (256–32768, default 32768), and `miss_guidance` (boolean, default false). Active context and explicit history are distinct |
| `memory_checkpoint` | Resume: only `action="resume"`, `task_id`. Save: `action="save"`, `task_id`, `checkpoint_id`, `expected_generation` (0 initially), `record_ids`, `pending_steps`, object `state`, `reviewed=true` |
| `memory_inventory` | Optional `state` (`all`, `active`, `provisional`, `superseded`), `limit` (1–50, default 50), `order="record_id_asc"`, `cursor`, `byte_budget` (1024–131072). Returns metadata only, not bodies or a total count |
| `memory_inspect` | Exact required `record_id`; optional `byte_budget` (1024–131072). Returns historical body, opaque labels and direct predecessor/successor IDs, not recursive history or automatically fetched source |

Example reviewed fixture write arguments:

```json
{"record_id":"cap-v1","kind":"requirement","text":"Do not exceed 50 ms for retry delay.","source_ref":"requirements.txt:reviewed fixture section","reviewed":true}
```

Only set `reviewed=true` after reading the actual requirement and checking for
sensitive content. Prefer an actual reviewed revision in the label when one
exists. Never fabricate one. Labels are caller assertions, not authenticated
provenance or permission to fetch a path/URL. The narrow sensitive-content
guard is not comprehensive secret detection or redaction; sanitize **before**
writing. SQLite is not encrypted, and tool outputs may be retained elsewhere.

Maintain a short contemporaneous notebook: requirement/decision, current ID,
source path and actual revision, review scope, superseded predecessor, pending
work. Separate durable constraints from dated observations/test counts. At
continuation, consult source/Git/reports as well as memory. After a change,
review current source, explicitly supersede revised claims, inspect both
lineage ends, verify active search, and update the notebook. This costs human
work; automatic completion detection and automatic freshness updates do not
exist. A notebook/source search may be sufficient without episodic memory.

### Retrieval, inventory and freshness

To request manual recovery guidance, include `"miss_guidance": true` in a
`memory_search` call. The optional `miss_guidance` response appears only
when no active record was packed into the context; it also advises checking
byte-budget omissions. It is absent by default and on nonempty contexts.
It does not run another search or inventory, does not imply a record exists
or that information is absent, and does not verify historical assertions.
Guidance counts against the outer tool-response limit, not the context budget;
an oversized response fails rather than being truncated.

For example, after a successful empty search for `snapshots`, choose an
appropriate literal term such as `snapshot` manually. If needed, page
`memory_inventory` within its limit and follow `next_cursor` even on an
empty filtered page. Inspect a known ID with `memory_inspect`, checking its
state and provenance; compare the assertion with an authorized original source.
If no source establishes the answer, leave it uncertain. These examples do not
guarantee that either query matches a particular project.

Search ANDs literal text terms; no stemming, semantic matching, ID or source-
label index. In the P4I fixture, `delays`, a full question, `cap-v2` and a
source-only label all missed; `delay` found the current requirement. An empty
result does not prove absence. Use a specific known term, stop bounded
unsuccessful reformulation, then inventory and inspect or ordinary source
search. Do not discard negations/numbers merely to obtain a nonempty answer.

Follow inventory `next_cursor` unchanged with the same state/order until
`exhausted=true`. `limit` bounds rows **examined before filtering**; an empty
filtered page can still require continuation. Each page has its own snapshot:
inserts before the cursor are missed, later inserts may appear and earlier
state can change. Restart/review after writes; scans are not completeness
proofs. Inventory IDs permit exact inspection even when text search fails.
Inspecting superseded/provisional data does not make it active guidance.

Every successful response's `verification_scope` reports semantic freshness
and factual truth as `unverified`. MCP writes have null record fingerprints.
Null binding, active state, `stale=false` and even an exact HEAD match are not
current truth. Inventory/inspect make no HEAD comparison. Follow source
references manually before consequential reliance; the runtime cannot verify
that this review happened.

Record text is capped at 8192 UTF-8 bytes, source label 512, adapter write/task
ID 80, query 1024, candidate results 50 and explicit history IDs five. Inspect
accepts native IDs up to 128 characters. Checkpoint state plus pending steps
is capped at 8192 serialized bytes, selected IDs at 50. Tool-data responses
and request lines have 131072-byte caps; wire framing adds bytes. Search's
context budget excludes extra provenance/history/scope, which still count
toward the total response cap. Inventory/inspect budgets include scope.
`BudgetExceeded` is a failure, not a truncated successful result. Lower page
limit or inspect exact IDs; some large native records still cannot fit.
Inspection has a coarse SQLite-work quota and schema validation cost on every
call. Main-file admission is 64 MiB, not a WAL/backup retention quota.

### Checkpoints and explicit reconciliation

Save observable continuation state and eligible active IDs; never private
reasoning. Resume returns supported caller state/pending steps, not restored
files or an executing agent. Git checkpoints check HEAD/index/tracked bytes;
untracked/ignored files are excluded. Non-Git state is explicitly unverified.
Legacy Git checkpoints without that evidence require reviewed replacement.
Ambiguous legacy shapes retain the [documented limits](P3B_LEGACY_COMPATIBILITY.md).

On `StaleCheckpoint`, stop. Inspect current Git/source and pending work,
reconcile explicitly, then save a **new** checkpoint ID with the actual
expected generation and active IDs. Verify its resume. Do not change hashes,
patch stored state, silently restore files or retry around a generation
conflict. There is no automatic safe merge of conflicting continuation state.

## Owner-controlled retirement: disposable example only

For installed packages, preview with
`/path/to/venv/bin/python -m episodic_memory_codex.reset --root /path/to/project`.
The source-checkout script below remains supported. Both call the same guarded
implementation; neither is an MCP tool. Preview, stop all users, independently
inspect the target and token, then manually confirm only if the owner
authorizes the exact target. Never automate real-user confirmation. Backups and
external retained copies remain, reset is not secure erasure, and cooperative
locking is not universal process confinement.

Read the [P4H safety contract](P4H_OWNER_CONTROLLED_PROJECT_RESET.md). Stop
**all** selected-project users, including old/alternative launchers, scripts,
raw SQLite connections and backup tools. Wait for owned processes to exit;
do not kill unrelated processes. A successful lock probe is not proof that
all uncooperative readers stopped. The owner must control trusted paths and
prevent concurrent manipulation. Keep any desired backup separately and
record that it will survive. Only stopped, checkpointed, single-project schema
3 layouts are supported. Nonempty WAL, recovery-needed journals, orphan
sidecars, unsafe paths and known conflicts are refused without forced cleanup.

Using only the disposable `alpha_project` selected above:

```sh
"$alpha_python" "$tool_source/scripts/codex_memory_reset.py" --root "$alpha_project"
```

Review the exact project, relative database, artifact names, hashes and fresh
`confirmation` token. Do not open the DB or change its artifact set after
preview; even an ordinary read-only SQLite connection can create sidecars.
Only after owner review and stopped-user confirmation, copy that token:

```sh
read -r alpha_confirmation
"$alpha_python" "$tool_source/scripts/codex_memory_reset.py" --root "$alpha_project" --confirm "$alpha_confirmation" --quiescent
```

Never substitute the original research project root. Do not extract a token
and automatically execute deletion without review. The token binds target
state; it is not a human-authentication credential. There is no reset MCP tool.

Expect `completed`/exit 0 and empty remaining active artifacts, or inspect
`refused`/exit 2, `partial_failure`/exit 3. `remaining=null` means unknown,
not empty. Multiple unlinks are not atomic; partial failure requires owner
review and no automatic retry/restore. Configuration/source/directories are
retained. Only the exact main DB and three permitted sidecars are targets.
An absent store reports `already_absent`; it never initializes automatically.

After completed reset and separate approval to reinitialize:

```sh
"$alpha_python" "$tool_source/scripts/codex_memory.py" setup --root "$alpha_project"
```

Start a fresh configured server; verify health and empty/exhausted inventory.
Old record IDs/tasks must be unavailable. New reviewed formation is separate.
Supersession preserves history; active-store reset removes selected paths;
backups, exports, external transcripts, OS snapshots and recoverable storage
remnants remain. No secure-erasure, crash/power-loss durability or universal
concurrent-writer guarantee follows.

## Stop and troubleshoot

| Observation | Required action |
| --- | --- |
| Fewer than seven tools or missing scope | Check reviewed launcher/source; arrange authorized stop/restart and rediscovery |
| `StorageBusy` during maintenance | Stop/close all selected-project users; never bypass leases |
| Reset refuses stale token or layout | Retain receipt, inspect actual artifacts and obtain owner review; do not delete sidecars manually to force acceptance |
| `partial_failure` or unknown remaining state | Stop all use; investigate retained files/backups before any further authorized maintenance |
| Missing database / incompatible schema | Report unavailable; use separate explicit setup/migration review, no silent initialization during retrieval |
| Sensitive-content rejection | Do not weaken the guard; review inputs/stored data and retained copies; absence of rejection is not safety certification |
| Foreign-project or malformed input error | Correct selected root/arguments; never broaden scope to make lookup succeed |
| Unexpected integrity error, leaked data or unsafe deletion | Stop the alpha, preserve sanitized evidence and request bounded review; no automatic repair |

Selective deletion, portable export, automatic retention, runtime revision
attestation and representative human/agent efficiency are not established
capabilities. Any alpha launch, source repair, platform expansion or model
experiment needs separate authorization.
