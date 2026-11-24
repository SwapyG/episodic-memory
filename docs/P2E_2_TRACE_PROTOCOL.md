# P2E-2 observable development trace protocol

Version: `p2e2-trace-1`. Date: 2026-11-24. Scope: opt-in, offline import and verification of manually prepared observations from this authorized repository. This is separate research tooling, not a memory runtime change, automatic recorder or agent framework. **REAL TRACE PENDING.** Synthetic records exist only in unit tests and establish parser/storage behavior, not research evidence.

## Source authorization and privacy workflow

1. Obtain explicit authorization for a particular repository/session export, allowed fields and intended local use. This phase does not authorize harvesting personal chats, unrelated repositories or private workspaces. A current conversation or retrospective report is not automatically a complete exported trace.
2. The user manually exports/provides the approved observable records. Before placing anything in the import directory, review and redact credentials, personal messages, unrelated content and unnecessary sensitive data. Never request or retain hidden chain-of-thought. Observable requirements, final decisions and tool interactions are eligible; private reasoning is not.
3. Keep only the sanitized export under this repository's ignored `.local/` directory. Compute SHA-256 over its exact sanitized bytes. Record whether review removed content (`redacted`) or found no removal necessary (`reviewed_no_removal`). Hashing does not anonymize low-entropy secrets: do not retain original secret hashes or raw sensitive values as redaction identifiers.
4. Manually normalize eligible observations into the strict JSON batch below. Cite sanitized source hashes and source event/line locators. For a redacted requirement, record an explicit gap instead of inventing its value. Preserve wording, negations, numeric values and observed order. A later interpretation is a separate annotation, never silently substituted original evidence. Maintain redaction reasons/affected locators in a reviewed source note or gap, without copying removed content.
5. Supply an opaque local `authorization_ref` identifying the approval and set `reviewed_redacted=true` only after human review. The tool validates syntax and the attestation, not the underlying authorization. Its narrow credential-pattern rejection is supplementary; it cannot reliably identify all secrets, personal data or hidden reasoning embedded in free text.
6. Validate/import only the explicitly selected batch. No tool opens a cited source, searches for exports, intercepts an active session, invokes a recorded command or calls a network service. Source availability/authenticity is a separate manual review. Imported traces/databases are never Git deliverables or automatically uploaded.
7. Keep the returned head hash separately as a trusted receipt, under the same privacy controls. Verify against it after reopening. Keep unredacted sources outside this tool's ingestion scope. If sensitive material is accidentally imported, stop; deletion/re-export and filesystem/backups/WAL handling need an explicit incident procedure. Append-only is not secure erasure or encryption. No edit/delete/automatic sanitization API is offered.

Example commands, **not executed against real session data in P2E-2**:

```sh
mkdir -p .local/development-traces
# Manually place an authorized, reviewed normalized batch.json here first.
PYTHONPATH=src python3 -m episodic_trace validate --input .local/development-traces/batch.json
PYTHONPATH=src python3 -m episodic_trace import --input .local/development-traces/batch.json --store .local/development-traces/trace.db
PYTHONPATH=src python3 -m episodic_trace verify --store .local/development-traces/trace.db
# Add --expected-head SHA256_FROM_THE_IMPORT_RECEIPT for rollback detection.
```

`validate` accepts a standalone first batch. Later batches need existing earlier events for reference checks; `import` validates them inside a transaction and rolls back on failure. There is no implicit source discovery, format conversion or migration.

## Strict batch format

UTF-8 JSON; duplicate keys, invalid UTF-8, nonfinite numbers, unknown fields and unknown versions fail closed. Canonical stored bytes use Python JSON with sorted keys, compact separators, `ensure_ascii=False`, `allow_nan=False`; Unicode text is not normalized. This is a Python-defined serialization contract, not a claim of general canonical-JSON interoperability.

All listed fields are required; unknown observations use explicit `null`, not invented defaults.

| Batch field | Contract |
| --- | --- |
| `version` | Exactly `p2e2-trace-1` |
| `trace_id` | Opaque local identity; one trace per database |
| `origin` | `synthetic_test` or `real_export`; immutable across batches; declared, not authenticated |
| `authorization_ref` | Opaque local approval reference; required even for synthetic tests |
| `reviewed_redacted` | Exactly JSON `true`; submitter attestation, not an automatic privacy guarantee |
| `sources` | 1–32 distinct `{sha256, redaction}` descriptors of sanitized source bytes; redaction enum above; sources are never opened |
| `expected_head` | `null` on first batch; exact previous batch hash otherwise |
| `events` | 1–100 records below; IDs unique across the trace |

Identifiers (`trace_id`, authorization, event, task, session) match `[A-Za-z0-9][A-Za-z0-9_.-]{0,63}`. SHA-256 values are 64 lowercase hex characters. Authorization references should not contain names or personal identifiers.

## Event format

| Event field | Contract and evidence meaning |
| --- | --- |
| `id`, `task`, `session` | Opaque local identifiers; multiple sessions may contribute to one task |
| `order` | Consecutive integer 1..N across imported events; import/export sequence, not proof of causal or wall-clock order |
| `observed_at` | Original observable UTC timestamp `YYYY-MM-DDTHH:MM:SS[.ffffff]Z`, or `null`; never fill from file mtime or import time |
| `kind` | `requirement`, `decision`, `tool_call`, `tool_result`, `repository_read`, `documentation_inventory`, `notebook_write`, `memory_write`, `test_result`, `gap`, `annotation` |
| `source` | For original observations: `{sha256, locator}` referencing a source in this batch. Locator is `lines:start-end` (positive inclusive, at most nine digits each), or `event:ID` (1–64 letters/digits/underscore/dot/hyphen). For annotations: `null`. |
| `content` | Nonempty sanitized observed wording/result, at most 32768 UTF-8 bytes. For annotations only, explicit later analysis. Commands are inert text. |
| `references` | Up to 32 unique earlier event IDs of the same task; a tool result must reference an earlier tool call. A later-session result may reference an earlier-session call. |
| `supersedes` | Up to 32 unique earlier same-task IDs; only requirement-to-requirement or decision-to-decision. Explicit observed revisions, not inferred truth. Old records remain. |
| `git` | `{revision, dirty, tree_sha256}`; revision 40/64 lowercase hex or `null`, dirty boolean or `null`, tree digest or `null`. Records supplied observations; importer runs no Git command. |
| `files_consulted` | Up to 32 distinct `{path, sha256}` entries actually observed as consulted; relative repository paths, digest nullable if unmeasured |
| `documents_available` | Same bounded descriptor shape, separately recording availability; availability is not consultation |
| `metrics` | `{duration_ns, input_tokens, output_tokens, cost}`; each count nonnegative integer at most 2^63−1 or `null`. Booleans are not counts. Cost is `null` or `{currency, amount}`; currency exactly three uppercase letters, amount a nonnegative decimal string with ≤9 integer and ≤9 fractional digits. |
| `outcome` | `pass`, `fail`, `error`, `unknown` for a test_result; `null` for other kinds |

Repository paths cannot be absolute, escape via `..`, include empty/dot segments, backslashes, control delimiters, `.git`, `.local`, `.aws` or `.env*` segments. These exclusions prevent accidental source-pointer disclosure; they are not a comprehensive sensitivity classifier. Never put secrets in path names. Sources with such paths should be omitted with a declared gap.

Annotations require at least one earlier same-task reference; they cannot supersede originals. Original events cannot reference annotations as source evidence. This preserves structural separation, not proof that an importer has labeled prose honestly. Test-result content should retain observed command/outcome details; numeric counts are not parsed or independently verified from prose.

If an approved snapshot is measured, define `tree_sha256` as SHA-256 of canonical JSON mapping relative reviewed repository paths to SHA-256 of exact file bytes, with the path inclusion/exclusion list recorded in the sanitized source. A Git revision alone omits dirty/untracked state. If the scope/digest was not measured, use `null`; no snapshot reconstruction is attempted. Git hashes are identifiers here and do not authenticate history.

Duration/tokens/cost must cite the original measurement in source content/locator. Zero means an observed zero; `null` means NOT_MEASURED. Duration is the observed operation's elapsed monotonic time, if exported, not inferred timestamp subtraction. A generic timestamp does not establish duration. Imported metrics are not automatically measured by this tool. Annotations are excluded from missing-observation and clock-regression counters. Any per-event field counts use `events - annotations` as their denominator.

Clock reversals within each task/session are reported, not repaired or used to reorder events. Cross-session source order requires manual evidence review. Explicit `gap` observations retain known omissions; unknown omissions remain possible. Event orders being consecutive does not prove that all source events were captured.

## Archive, integrity and resource contracts

A separate SQLite archive has `application_id=0x50324532`, `user_version=1`. This is unrelated to memory-runtime schemas 1–3. The only user table is `batches(seq INTEGER PRIMARY KEY, body BLOB NOT NULL, hash TEXT NOT NULL UNIQUE)` with UPDATE/DELETE rejection triggers. Body is canonical batch JSON; hash is SHA-256(body), binding `expected_head` and all fields. Full schema identity is checked; foreign/incompatible databases fail without migration.

`import_batch(source, destination)` reads only a bounded input file, opens `BEGIN IMMEDIATE`, verifies all previous batches and references, checks expected head/trace/origin, inserts one batch and commits. A stale head or retry of a committed batch is a typed `head_conflict`; verify and retain the existing receipt rather than duplicate it. Threads/processes create separate connections per call; no shared connection is exposed. Every verify uses a single read transaction. No mutable current-head record is needed.

SQLite synchronous FULL and a 3000 ms busy timeout are requested. No forced WAL change, automatic retry, fallback service or background worker. Invalid import may leave a newly created empty database file, but no committed invalid batch/schema. Failure in a later import preserves prior committed batches. Statement/commit failure tests are injected; there is no claim of power-loss, OS-crash or hostile-filesystem durability.

| Resource | Fixed initial ceiling |
| --- | ---: |
| Input/stored batch | 1 MiB (1048576 bytes), checked both raw input and canonical serialization |
| Serialized event | 64 KiB (65536 bytes), including metadata |
| Content per event | 32 KiB (32768 UTF-8 bytes) |
| Events per batch | 100 |
| Batches per archive | 128 |
| Canonical body bytes per archive | 8 MiB (8388608 bytes) |
| Events per archive | 4096 |
| Database/file input size precheck | 32 MiB (33554432 bytes) |
| Sources, each reference list and each path list | 32 |
| Relative path | 512 UTF-8 bytes |

Ceilings are constants, not user-configurable overrides; changing them requires tests and a reviewed compatibility decision. Verification materializes at most the bounded trace, so it is not a streaming large-archive implementation. SQLite/Python overhead is additional to body bytes; no hard RSS guarantee is claimed. Import length checks precede fetching stored body values.

Oversized input fails; the tool never silently truncates observations. If an approved source needs selected excerpts to fit, the user must retain exact source locators and declare the omitted scope as a gap. Such a partial import must not be presented as a complete session trace.

All source/database paths must be under this repository's ignored `.local/`, with existing parent directory. Ordinary files only: symlinks, multiple hard links and special files rejected; new database mode is 0600. Parent permissions and backup protection remain user responsibilities. Path checks are not a defense against an adversarial local user racing filesystem changes. No arbitrary code from an import is executed.

`verify(path, expected_head=None)` returns counts, origin, latest hash, unknown-field counts, declared gaps, clock regressions and `authenticity=NOT_VERIFIED`, `completeness=NOT_ESTABLISHED`. It does not return raw content. The trusted expected head detects deletion of a suffix or rollback to an older valid archive. Without it, a valid prefix is indistinguishable from the complete trace. Hashes and append-only triggers do not defeat an attacker able to rewrite the database, rehash records or replace receipts.

Errors are `TraceError` with payload-free codes (CLI exit 2); successful CLI results exit 0. Examples: `format_version`, `invalid_json`, `duplicate_key`, `review_required`, `source_reference`, `event_order`, `invalid_reference`, `annotation_as_evidence`, `head_conflict`, `trace_identity`, `integrity_error`, `store_schema`, `store_busy`, `storage_error`, resource/path codes. Invalid calls never echo event content or SQLite error text. CLI argument-usage errors are argparse diagnostics, not data validation results.
