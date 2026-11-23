# P2D-O cost-event contract

Version p2do-1. [Protocol](P2D_O_PROTOCOL.md). No inference economics or successful-agent-task cost is measured.

The ledger is a strict sequence of bounded logical events: `sequence`, `stage`, `operation`, `units`, `bytes`, `outcome`, `retry_of`. Stages are formation, memory_write, memory_read, repository_search, reconstruction, work, retry, evaluation and clarification. Operations are copy/read/write/git/fixture/oracle/request. Outcomes include failed, unavailable, invalid and timeout; failed work is never removed. A retry references an earlier event. Integer counts reject booleans/negatives; maximum 256 events and 4 MiB summed logical bytes per smoke case, with failure before appending an over-budget event. Export validation recomputes totals and exact sequence structure.

| Resource | Offline treatment | Future requirement |
| --- | --- | --- |
| Memory formation/updates | Count bytes copied from complete observations in the fixture setup. No extraction or expert-priority labeling. | Measure annotation minutes, extraction tokens/time, revisions and failed formation. Human effort here is NOT_MEASURED, not free. |
| Memory DB writes/reads | Ledger stages exist; no DB control runs in fixture smoke, so none is fabricated. | Wrap unchanged runtime calls, count operations and bytes; charge indexing, reads and failed transactions. |
| Repository search | Count local Git inspection operation and UTF-8 response bytes; normal file/source access remains allowed. | Record all repository searches/tools, CPU/time and exposed bytes, not just memory API calls. |
| Reconstruction | Count archive-read attempt even when unavailable and count the returned JSON bytes. | Charge source reacquisition, public tests and repeated work under equal access. |
| Failed work/retries | Count every fixed program submission and retry transition; record failed oracle outcome. | Keep all attempted edits, failed tool/model work and retries; no successful-only denominator. |
| Completion/constraints | Oracle verdicts and exact functional/immutability counts, separate clarification outcomes. | Agent completion requires actual executed trajectories, not these fixtures. |
| Evaluation | Count serialized request/response bytes and oracle invocation; timing separately in nanoseconds. | Keep evaluation overhead separate from policy-operating cost to avoid double counting. |
| Inference, cache, currency | NOT_MEASURED. No calls, tokens, prices or dollar conversion invented. | Separately approved provider/caps and complete telemetry. |
| Physical I/O, peak RAM, CPU and human formation | NOT_MEASURED by this logical ledger. Small corpus bytes and wall timings can be reported separately. | Instrument independently; logical bytes are not SQLite pages, network bytes or resident memory. |

Repository fixture materialization is setup work, not memory policy overhead. Git initialization/staging/object compression is not represented as physical I/O; logical writes and commits are counted only at the declared boundary. Every known program is a supplied test artifact; no code-generation effort is inferred. Retry markers are transitions with zero bytes, not duplicate charging of subsequent evaluations. `operations` sums declared logical units across stages and must not be called tool-call count.

Timing is variable and excluded from deterministic result hashes; completion manifests still hash timing files independently. Unavailable/unmeasured data stay explicit. No cost-per-success ratio is emitted because scripted qualification success is not agent success. The future objective remains all formation and operating cost over all attempts divided by genuine successful trajectories, subject to a prospectively accepted success floor. Statistical thresholds from P2C were proposals, not adopted measurements or established power claims here.
