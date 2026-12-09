# Local developer quickstart

This local candidate stores reviewed engineering notes in SQLite, supports
search, revision history and checkpoints, and exposes seven MCP tools. It aims
to help preserve task context; benefits and cost savings have not been
established. It is not a published package.

Tested on macOS arm64, Python 3.14.5 and SQLite 3.53.4 with FTS5. Python 3.12+
is declared; other platforms and Python versions remain unverified. Git, a
trusted local filesystem and POSIX locking are required. There are no declared
third-party runtime dependencies.

This model-free walkthrough creates a new disposable environment and synthetic
Git project under `/private/tmp`. It records a reviewed example, demonstrates a
literal search miss and manual recovery, revises the source and memory, inspects
history, saves/resumes a checkpoint, and previews retirement. It does not launch
an authenticated agent. The wheel is a local build artifact, not part of the
Git repository or a published release. Before running, obtain or build the
candidate locally and set `P7A_WHEEL` to its absolute path.

```sh
set -eu
unset PYTHONPATH
export PYTHONNOUSERSITE=1
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
wheel=${P7A_WHEEL:?Set P7A_WHEEL to the local candidate wheel path}
work=$(mktemp -d /private/tmp/p7a-demo.XXXXXX)
project="$work/project"
mkdir -m 700 "$project"
python3 -m venv "$work/venv"
python="$work/venv/bin/python"
"$python" -m pip --isolated install --no-index --no-deps "$wheel"
"$python" -c 'import sqlite3; c=sqlite3.connect(":memory:"); c.execute("CREATE VIRTUAL TABLE probe USING fts5(body)"); print("SQLite",sqlite3.sqlite_version,"FTS5 available")'
printf '%s\n' '.local/' '.codex/' > "$project/.gitignore"
printf '%s\n' 'Synthetic requirement: no more than 5 retries.' > "$project/requirements.txt"
git -C "$project" init --quiet --template=
git -C "$project" add .gitignore requirements.txt
git -C "$project" -c user.name=Synthetic -c user.email=synthetic@example.invalid commit --quiet -m 'Synthetic starting point'
"$python" -m episodic_memory_codex setup --root "$project" --configure
printf '%s\n' '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18","capabilities":{},"clientInfo":{"name":"quickstart","version":"1"}}}' '{"jsonrpc":"2.0","id":2,"method":"tools/list","params":{}}' | "$python" -m episodic_memory_codex.launcher serve --root "$project"
"$python" -m episodic_memory_codex call --root "$project" --tool memory_record --arguments '{"record_id":"retry-v1","kind":"requirement","text":"Synthetic requirement: no more than 5 retries.","source_ref":"synthetic:requirements.txt","reviewed":true}'
"$python" -m episodic_memory_codex call --root "$project" --tool memory_search --arguments '{"query":"retry","miss_guidance":true}'
"$python" -m episodic_memory_codex call --root "$project" --tool memory_search --arguments '{"query":"retries"}'
printf '%s\n' 'Synthetic revision: no more than 3 retries.' > "$project/requirements.txt"
"$python" -m episodic_memory_codex call --root "$project" --tool memory_supersede --arguments '{"record_id":"retry-v2","kind":"requirement","text":"Synthetic revision: no more than 3 retries.","source_ref":"synthetic:requirements.txt:revised","reviewed":true,"supersedes":"retry-v1"}'
"$python" -m episodic_memory_codex call --root "$project" --tool memory_inspect --arguments '{"record_id":"retry-v1"}'
"$python" -m episodic_memory_codex call --root "$project" --tool memory_checkpoint --arguments '{"action":"save","task_id":"retry-task","checkpoint_id":"cp1","expected_generation":0,"record_ids":["retry-v2"],"pending_steps":["Review retry implementation"],"state":{"stage":"reviewed"},"reviewed":true}'
"$python" -m episodic_memory_codex call --root "$project" --tool memory_checkpoint --arguments '{"action":"resume","task_id":"retry-task"}'
"$python" -m episodic_memory_codex.reset --root "$project"
printf 'Disposable example location: %s\n' "$work"
```

The discovery server exits on EOF; subsequent calls and checkpoint resume run
in fresh processes. The `retry` query intentionally misses `retries`; the next
manual query retrieves the record. For real work, inspect sources and approve
exact record and checkpoint contents. The example's `reviewed` flag is not a
substitute for human review.

Reset above is preview only. Actual deletion requires separate owner approval,
review of the exact target and token, and quiescence; never automate real-user
confirmation. Reset is not secure erasure, and backups and client logs may
retain data. SQLite is not encrypted. Active records and fingerprints are not
authenticated truth; an empty search does not establish absence. Git checkpoint
compatibility covers HEAD, index and tracked bytes, not ignored files, and does
not restore the filesystem. Cooperative leases are not full client or process
confinement. Authenticated client use needs separate authorization and assessed
data, provider and tool boundaries.
