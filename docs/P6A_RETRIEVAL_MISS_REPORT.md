# P6A — bounded retrieval-miss assistance

Starting HEAD: 4c894b607fac8daa2617a96ae2dadcf04edec712. Baseline command:
`PYTHONPATH=src python3 tests/run_offline.py`: 453 tests passed in 26.862 s,
network audit attempts 0. Pre-existing tracked and untracked owner changes were
present; this phase preserves them.

## Approach selected before implementation

Extend the existing seven-tool MCP search with optional boolean
`miss_guidance`, default false. When explicitly true and the successfully
assembled active context contains no records, return one short constant
guidance field within the existing outer response limit. No follow-up operation,
query change, automatic inventory, source read, memory mutation or new tool is
introduced. A nonempty context returns the ordinary response even with the flag.
Strict boolean validation rejects malformed options. The wording must describe
the empty *packed context*, because budget omissions can produce an empty context
even when retrieval found matching records; it cannot claim absence of a match
or promise that any record exists. Explicit historical records are separate.

This opt-in extension preserves default results and existing error semantics.
Guidance is included in the existing 131072-byte tool-response guard, not the
256–32768 byte active-context budget. Source assertions and freshness remain
unverified. No change to core FTS, ranking, selection, fingerprint or storage
semantics is intended.

## Baseline synthetic reproduction

The disposable fixture has superseded `a-old` (“Old snapshot policy.”),
active `b-current` (“Current snapshot policy.”), provisional
`c-provisional` and a separate project's `foreign-id`. Under the unchanged
literal AND/current-state contract:

| Query | Returned active IDs |
| --- | --- |
| snapshot | b-current |
| snapshots | none |
| snapshot policy | b-current |
| snapshot unrelated | none |
| neverpresent / foreignsecret / provisional / Old | none |

The exact-term hit, inflection miss, conjunction miss, absent, foreign,
provisional and superseded cases were reproduced. A miss is not evidence that
the store contains relevant information. Query length remains 1024 UTF-8 bytes,
candidate/result limit 50, search context 256–32768 bytes and outer response
131072 bytes. The existing code's response guard applies after guidance.

## Verification

- Before change: `PYTHONPATH=src python3 tests/run_offline.py`: 453 passed in
  26.862 s; zero network audit attempts.
- Before implementation, `PYTHONPATH=src:tests python3 -m unittest -v
  test_codex_miss_guidance.MissGuidanceTests.test_baseline_literal_contract_and_isolation
  test_codex_miss_guidance.MissGuidanceTests.test_opt_in_only_empty_and_no_implicit_calls`
  produced one expected error: old request validation rejected the new option.
  The baseline reproduction passed.
- `PYTHONPATH=src:tests python3 -m unittest -v test_codex_miss_guidance`:
  five tests passed in 0.322 s. Tests cover default/nonempty compatibility,
  strict flag validation, source uncertainty, isolated records, actual MCP
  subprocess workflow, empty-page continuation, exact inspection, no implicit
  adapter follow-up or logical store change, injected failure and byte limits.
  A matching record omitted by a 512-byte context is explicitly distinguished
  from evidence of an absent match.
- After change: `PYTHONPATH=src python3 tests/run_offline.py`: 458 passed in
  25.733 s, network audit attempts 0. The suite includes frozen registration
  and old core retrieval/context, fingerprint, project, transport, request-ID,
  inventory and inspection regressions.
- `python3 -m py_compile src/episodic_memory_codex/__init__.py
  tests/test_codex_miss_guidance.py`, `git diff --check`: exit 0.
- Frozen P5B v1/v2 oracle hashes remain respectively
  `513db6d1c35b62c612c00d85cbbb0074c263116e6c1879ae360355db5cb28883`
  and `fa4bef9ebabbc6b946280b49d30fc965c5d7f13acddb2eb8f32163ec68bed74e`.

All test data and source-verification examples were synthetic. Programmatic
guidance is constant and query-independent; it does not verify that original
sources are accessible or that a user's chosen query will succeed. Its presence
does not establish semantic recall, user benefit, memory effectiveness or cost
savings. The seven-tool schema has an additional optional property, so clients
that cache tool definitions must rediscover them to use it; default callers need
no new field. A running server must be restarted by its owner to load new code,
but this phase did not restart the original server or modify its store/config.
Only the active-context section triggers the guidance; explicit history remains
separately labelled. No novel feature, model session, API call or paid service
was involved.
