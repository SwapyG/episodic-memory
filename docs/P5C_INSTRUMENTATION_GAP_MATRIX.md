# P5C-F — instrumentation coverage and gaps

2026-12-08. **No P5C capture system was implemented or enabled.** The existing
`p2e2-trace-1` importer in `src/episodic_trace/__init__.py` validates reviewed
human-supplied batches, but does not intercept sessions, verify cited source
contents or establish completeness. Its fields can be supplied, null or wrong;
validation is not evidence an event occurred. `tools/memory_call_guard.py`
intercepts only cooperating MCP stdio calls; its counter can be shared by
cooperating processes but is bypassable via unguarded servers, shell and DB.
Historical `.local/p5b-20261205/run_authorized_session.py` filtered client events
to types and retained total status/count, not individual call names or results.
Current status is **NOT READY**; no hidden reasoning, raw private transcript or
additional session capture is authorized.

For every row: `required` means proposed prerequisite for valid P5C execution,
not an existing implemented guarantee. Candidate remedy is a future separately
authorized task. Validation legend: **S** = synthetic event fixtures including
missing/duplicate/out-of-order/tamper cases; **P** = subprocess/restart/race and
alternate-path probes with harmless data; **I** = independent reconciliation of
events, source, patches and outcome. Validation must cover expected loss and
privacy redaction, not only a happy-path callback.

| Event / required measurement | Existing mechanism and evidence | Coverage, bypass and privacy | Minimum proposed remediation / validation; required? |
| --- | --- | --- | --- |
| Experiment ID | Trace batch `trace_id`; P5A worksheet manual | Caller assertion; no experiment/arm binding or live completeness; ID can link subjects | Register opaque experiment ID in reviewed event schema; S/I; **yes** |
| Task ID | Trace event `task` | Manual/imported; not a guarantee it matches running task | Bind pre-registered task ID to actual run, S/I; **yes** |
| Family ID | None explicit in trace schema | Grouping can be invented after results | Pre-register independent family mapping, hash/lock, S/I; **yes** |
| Condition A/B | No enforced field in trace | Wrong-arm classification or hidden tools can contaminate; metadata sensitive in blinded review | Add controller-owned condition and blinded reviewer mapping, S/P/I; **yes** |
| Session ID | Trace `session`; P3B-FINAL PID/thread in private receipts | Self-reported; sessions may reuse state; IDs are not proof of independence | Capture actual fresh process/thread and parentage where available, S/P/I; **yes** |
| Process ID and lifecycle | P5B supervisor records PID/elapsed/exit | Only supervisor-owned process; child/provider identity, detached descendants or actual remote stop unknown | Capture supported lifecycle, termination and gaps, synthetic children/P; **yes** |
| Effective model/client configuration | P4C schema reports requested/resolved fields; P5B reported client/login | Configured differs from effective; hidden provider revision and fallback unknown; config may contain secrets | Record allowed sanitized client/model/settings, schema and reported resolution; validate against plan, S/I; **yes for observable fields** |
| Event ordering/timestamp | Trace `order`, optional UTC `observed_at` | Imported ordering is supplied; clock skew/concurrent tools and loss not resolved | Controller sequence IDs, monotonic time and explicit gaps; S/P; **yes** |
| Memory call attempt/result | Guard sees `tools/call`; adapter returns payload-free errors | P5B supervisor discarded names/results; guard can be bypassed/restarted and counts rejected calls only within its path. Call metadata can reveal sensitive interests | Versioned reviewed metadata-only interception with explicit coverage/bypass tests; S/P/I; **yes for treatment** |
| Retrieval success/failure | `Adapter.call(memory_search)` returns active context or typed failure | Empty result != absence; response not necessarily observed/retained; absence of a call != failure | Capture status and explicit empty/error distinction with loss markers; S/P/I; **yes** |
| Returned record IDs/revisions/count | Search `active_context`, `provenance`, `explicit_history`; inspect metadata | No built-in session ledger; revision is lineage/fingerprint metadata, not semantic truth; IDs/labels can be sensitive | Capture approved opaque IDs/state and counts, hash/bind source review; S/P/I; **yes where assessed** |
| Returned bytes | Caller can measure transport/tool-data bytes; P3B/P4A report samples | Scope differs; bytes != tokens; P5B did not retain individual responses | Record byte scope/count without payload, reconcile framing; S/P; **yes if cost assessed** |
| Retrieval latency | Caller monotonic timing possible; historical client samples | Includes client scheduling, not DB-only; clocks/startup/parallelism; P5B individual events unavailable | Timestamp dispatch/response, timeout, scope; compare synthetic timed backend; S/P; **yes** |
| Source consultation | Trace `repository_read` and `files_consulted` manually supplied | Shell reads, editors, caches and model context bypass manual entries; paths can reveal private data | Observe permitted sources where technically possible, bind known gaps; do not infer unseen reads; P/I; **yes or explicitly unknown** |
| Test execution/results | Existing test stdout/exit; trace `test_result` | Agents may run commands outside observer; test-output bodies can expose data; candidate can tamper | Controller-owned commands, hashed test inputs and outcome receipt, tamper tests; S/P/I; **yes** |
| Patch creation/scope | Git diff and file hashes in P5B receipts | Untracked/ignored files, symlinks, config hooks or a post-check change can evade incomplete inventory | Hash full approved tree and reject forbidden paths before/after; adversarial P/I; **yes** |
| Incorrect/repeated actions | P5B has no retained action trace; P3B private events show some actions | Matching a prior error requires original source evidence and independently observed action; no private reasoning | Define prior error/opportunity and reviewer-coded observable action; S/I; **yes for repeated-error endpoint** |
| Restart/recovery | Checkpoint metadata and guarded generation in runtime | Not a session process identity or external file restore; logging can miss restarts | Observe process start/exit and cross-process budget state, P/I; **yes** |
| Guarded call count | `SharedBudget.consume` uses flock/fsync; unit tests + actual subprocess | Cooperating paths only; direct DB/server, counter manipulation, restart with different file, compound calls not covered | Bind controller-owned counter to all permitted paths, audit denied/bypass attempts; P/I; **yes** |
| Direct access and other tool paths | P4C canary probe demonstrates broad-read risk | This session's tools, connectors, browser and MCP have separate controls; path canaries do not prove universal enforcement | Inventory/effectively disable or confine each path and test harmless canaries; P/I; **yes** |
| Input/output tokens | Client schema supports usage fields; P5B `turn.completed` reported totals | No universal per-tool attribution, completeness or cost proof; telemetry itself may expose data | Approved provider counters and coverage/reconciliation; S/I; **required for token comparison** |
| Cached input/cache writes | P5B reported aggregate cached-input subset and cache-write count | Provider-specific ordering/cache state and pricing unknown; cache not same as output or saved work | Record scope/counters and matched-order policy; S/I; **required for cache-cost claim** |
| Economic resource use | Trace accepts optional currency amount; P5B local process duration | No attested billing, formation, human or provider retry accounting; imported cost is assertion | Preapprove rate basis, record per-stage costs/missingness, reconcile without double counting; S/I; **required for economic endpoint** |
| Elapsed and resource limits | P5B timer/kill group and one status receipt | Local stop not remote cancellation; no universal memory/disk/CPU guard | Controller monotonic intervals and verified process-tree cleanup/quotas, P/I; **yes for declared limits** |
| Owner review/intervention | P5A blank manual worksheet; explicit record review convention | Human timing, omissions and observer effect unmeasured; no automatic consent verification | Log only approved action/time/category with owner review, S/I; **yes** |
| Validity and missingness | Trace supports `gap`/annotation and null metrics | No mandatory arm validity assessment or independent scoring | Define all-assigned operational denominator, valid-run denominator and unknown handling, S/I; **yes** |

In all cases: `UNKNOWN` remains unknown; use secure local storage and obtain
owner consent for fields, access, retention and backups before capture. A
separate observer may record observable actions, not private reasoning. No
instrumentation result from this design is an actual P5C measurement.
