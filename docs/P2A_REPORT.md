# P2A — offline benchmark harness and frozen baselines

Date: 2026-11-21 (Australia/Perth). **P2A gate PASSED locally; READY for separately authorized P2B planning/execution.** No held-out baseline evaluation, full comparative campaign, new memory algorithm, model call, agent, paid service, UI or deployment was performed.

## Baseline and scope

The initial tree contained the completed but uncommitted P1B–P1D work. The unchanged offline suite passed **133 tests in 1.391s**, with zero network audit attempts. The existing P1D structural check passed 48 text files/111 links/133 methods. To satisfy this phase's clean-baseline prerequisite, the reviewed work was committed locally:

```text
aec94d6cce490d4372a6b9f1bffbcf97be17a3bf
Complete P1B through P1D memory runtime and recovery gates
```

`git status --porcelain` then returned no output. The prior P1A HEAD was `223788313d2fbcbbd98533a91e75803523c72395`. No push occurred. P2A changes remain uncommitted; experiment provenance records the exact HEAD, dirty marker, working-tree hash and frozen implementation hashes rather than presenting an uncommitted harness as part of that commit.

The latest authorization supersedes the broader roadmap's scripted-agent and retention/deletion work and its additional future baseline suggestions. This phase implements only four specified memory baselines, exact synthetic evidence oracles and small smoke checks. Research hypotheses H1–H8, task-success floor tau, noninferiority margins and economic outcomes remain untested. Existing runtime algorithms, schema and all 133 earlier tests are byte-identical to the clean baseline; an automated test compares their contents to that commit.

## Added and modified files

Added:

- [P2A_BENCHMARK_SPEC.md](P2A_BENCHMARK_SPEC.md), [P2A_ORACLE_AND_METRICS.md](P2A_ORACLE_AND_METRICS.md), [P2A_BASELINES.md](P2A_BASELINES.md), and this report.
- [protocol.json](../benchmarks/protocol.json): frozen dataset, baseline, implementation/specification hashes and smoke limits.
- [__init__.py](../src/episodic_bench/__init__.py), [common.py](../src/episodic_bench/common.py): benchmark versions, typed errors and neutral canonical encoding.
- [fixtures.py](../src/episodic_bench/fixtures.py), [manifest.py](../src/episodic_bench/manifest.py): deterministic synthetic sources, separately declared truth, schema/hash/split/oracle validation.
- [policies.py](../src/episodic_bench/policies.py): visible-only fixture setup and B0–B3 adapters.
- [metrics.py](../src/episodic_bench/metrics.py): independent exact scoring and macro/micro summaries.
- [runner.py](../src/episodic_bench/runner.py), [recover.py](../src/episodic_bench/recover.py), [__main__.py](../src/episodic_bench/__main__.py): bounded smoke execution, fresh-process recovery, artifacts/rescoring and CLI.
- [test_benchmark.py](../tests/test_benchmark.py): 26 new tests, including scorer mutations and baseline-byte regression checks.

Modified: [AGENTS.md](../AGENTS.md), [README.md](../README.md), [REQUIREMENTS.md](REQUIREMENTS.md), [IMPLEMENTATION_ROADMAP.md](IMPLEMENTATION_ROADMAP.md), [BENCHMARK_PROTOCOL.md](BENCHMARK_PROTOCOL.md). These record authorization, scope, interfaces and stop gates. No file under src/episodic_memory, existing test/helper/measurement file, package metadata or earlier report was changed by P2A. Runtime package version remains 0.4.0; benchmark protocol version is p2a-1. No dependency was added or installed.

## Architecture and frozen workload

The harness is a separate package. Generator -> manifest/oracle validator -> visible-only fixture/store preparation -> baseline -> independent scorer -> JSON/CSV/Markdown exports. The scorer does not invoke selection. Policies do not import oracle, manifest or generator modules. Hidden required IDs, expected wording, conflict groups and labels are not supplied to policies. This separation is tested by changing oracle/label data while holding visible input fixed and observing identical output/source IDs.

32 frozen cases span 16 families with two horizon sizes each (8/80 distractors): 6 train, 8 dev and 18 test. Families include exact numbers, file/symbol identity, revision/provisional state, early negated requirements, recovery, mandatory overflow, Unicode, explicit supersession, contradictory numeric decisions, low lexical overlap, high-overlap irrelevant statements, project namespace collisions, empty-query controls, absent evidence, constrained budgets and unresolved opposing requirements. Primary evidence is early; replacements/opposing statements appear midway; distractors are not all relevant. Event/project/episode boundaries and fixed seeds are explicit.

Case IDs and family/template groups are stable. All family variants remain in one split; nuisance text templates differ by split. Validation rejects cross-split family/template reuse and near-duplicate normalized token sets at Jaccard >=0.8 across source and expected text. This is a lexical contamination screen, not a semantic guarantee. Test data are synthetic and inspectable by developers; held-out here means excluded from tuning/evaluation execution, not secret provenance or certified contamination freedom.

Source wording and expected wording are separately hand-authored. Oracle validation checks independent declared outputs against source chronology without running a memory policy. The fixture setup temporarily fixes synthetic UUID/time generation only, deriving source identity from visible data; production selection/eligibility/transactions are never patched. This setup patch ends before baseline execution and is not safe to share with concurrent unrelated runtime users in the same process.

Frozen budgets: ordinary cases 4096 bytes; crowded/Unicode 600; mandatory overflow 1. Bounded smoke execution permits at most four train/dev cases, exactly two repetitions and configuration seed 0. Query/result limits remain 1024 bytes/50; manifests are capped at 8 MiB/64 cases and each case at 512 events/8192-byte source payloads. The test split is rejected before fixture construction. Larger/full campaigns require a separately approved P2B change, not an undocumented CLI override.

Final freeze identifiers, recorded before the final manual smoke checks:

```text
protocol version: p2a-1
generator version: synthetic-1
dataset SHA-256: c2aadb2eaebfa871ff3e208d5c6accf2d894e381dafb46e090236c15efc287cb
protocol SHA-256: 1f1ad46fb8dbf3a4277876e7a53e6a9003c9585d8ed7c72c4ca6e25db0722a33
```

The lock binds all benchmark/runtime Python implementation files and the three normative P2A documents. It was finalized during harness development, after correctness fixes and before the final smoke. No held-out outcomes were observed before or after freeze. No selection algorithm or workload was tuned in response to comparative held-out results; no such results exist. The report and timing artifacts are not part of the normative lock.

## Baselines and fairness

B0/full-1 includes the entire eligible record history in ingestion order or returns explicit overflow without truncation. B1/recent-1 greedily fits whole records newest-first. B2/fts-1 uses unmodified P1B literal FTS/BM25/ID ordering, cap 50, then whole-record byte packing. B3/current-v1 invokes unmodified P1C assembly. All share the same final project/state/fingerprint eligibility and visible evidence pool. No oracle requirement is automatically converted into a pin.

For caller-pinned contracts, B0–B2 are conservatively inapplicable; their definitions do not provide B3's required-context-specific failure/diagnostic contract. B0's full-history overflow is not necessarily mandatory-only overflow. Inapplicability is not success or failure and is reported with separate denominators. This restriction is explicit, not baseline weakening or a silent mandatory-first enhancement.

All actual serialized bytes count. B0–B2 use the common record/envelope fields with empty serialized omissions; B3 retains native omission metadata and its conservative envelope accounting. This can consume different amounts of metadata budget. There is no equal-content-length claim or padded-budget adjustment. Strict fidelity_success also penalizes irrelevant inclusion, so full-history inclusion of known distractors cannot pass that strict diagnostic even when required recall is complete. Component recall, contamination and budget metrics must be read separately; no baseline winner is inferred from this composite or smoke data.

The scoped match-count query for B2/B3 is diagnostic only, not a ranking feature. Its cost is included in adapter timings. Shared checkpoint recovery is a runtime correctness metric, not evidence that any selection baseline recovers better. Global FTS corpus statistics still follow production semantics and can reflect foreign/historical records even though their content is excluded.

## Scoring and edge cases

The normative formulas and denominator definitions are in [P2A_ORACLE_AND_METRICS.md](P2A_ORACLE_AND_METRICS.md). Exact required credit checks ID, wording, kind, polarity, final state, revision, ownership, source/spans and supersession. Offered duplicates/altered/unknown evidence incur fidelity errors. Required unavailable IDs remain in recall denominators; absent evidence cannot be silently treated as success.

Reported metrics cover required recall, constraint coverage, irrelevant inclusion, superseded/stale/current violations, project isolation, exact byte-budget compliance, conflicting-group representation, exact mandatory-overflow diagnostics, candidate truncation, recovery/replay, repeated-byte stability, serialized output size and raw latency. Recovery compares generation, boundary, exact caller state/pending steps, and later event sequences/wording after reopening in a fresh process.

Macro averages use defined per-case rates and report defined/applicable task counts. Micro averages sum evidence/group/attempt numerators and denominators before division. Zero denominators stay null/blank, never 100%. Inapplicable rows remain visible but do not enter applicable averages. Overflow returns no usable bundle and earns zero recall when required evidence exists; precision-like denominators are zero, not falsely perfect. Correct required overflow can pass its contract metric while failing strict evidence delivery. Empty controls may satisfy abstention while recall stays undefined.

Agent task success is always NOT_MEASURED. No executable coding agent or hidden code-edit oracle is substituted with recall. Byte savings are not tokens or monetary savings. No scientific feasibility, significance, generalization, novelty or performance-improvement claim is made.

## Tests and observed results

Commands actually executed for verification:

```sh
git status --short --branch
git rev-parse HEAD
PYTHONPATH=src python3 tests/run_offline.py
python3 -m compileall -q src tests
git diff --check
git diff --stat
git diff -- AGENTS.md README.md docs/BENCHMARK_PROTOCOL.md docs/IMPLEMENTATION_ROADMAP.md docs/REQUIREMENTS.md
```

The clean baseline was established with this local command after baseline tests/structural verification:

```sh
git add AGENTS.md README.md docs pyproject.toml src tests && git commit -m "Complete P1B through P1D memory runtime and recovery gates"
```

Final implementation verification observed:

```text
Ran 159 tests in 2.838s
OK
Network audit attempts: 0
```

**159 passed; 0 failures, 0 errors, 0 skips.** This includes the unchanged 39 P1A + 36 P1B + 26 P1C + 32 P1D tests, plus 26 P2A tests. Compilation and Git whitespace checks exited 0. New/untracked files also receive direct structural/whitespace checking, since tracked diff alone is insufficient.

The first development run of 154 tests found two failures and four errors, all in new harness tests: independently reconstructed source IDs used hyphenated UUID strings instead of the runtime's UUID hex, and a mutation fixture lacked its newly added source mapping. These were corrected without modifying runtime or earlier tests. The next 154-test run passed; additional malformed-artifact, conflict, ownership and path-traversal checks brought passing suites to 158 and then 159. No earlier assertion was changed.

| Gate | Tests | Passed methods | Evidence |
| --- | --- | --- | --- |
| E01 | E01Manifest | 5 | Stable generation/hash/split counts; tampering and source/oracle disagreement; missing truth; family/template/near-duplicate leakage; visibility fields and resource validation; protocol/dataset/code changes rejected. |
| E02 | E02Policies | 6 | B0 overflow/exact Unicode boundary; independent recent/lexical/assembly behavior; whole-record budgets; common stale/provisional/project eligibility; mandatory overflow/inapplicability; 80-match/50-candidate truncation; empty/literal queries; oracle isolation and deterministic source IDs. |
| E03 | E03Scoring | 7 | Exact negation/numeric metadata; mutated text/polarity/IDs/state/duplicates fail; stale/superseded/foreign predictions fail; full conflict pair succeeds and altered numeric side fails; missing evidence and zero denominators; malformed envelopes; over-budget and unstable results; independently checked macro 0.75 versus micro 0.6 example. |
| E04 | E04Runner | 8 | Held-out/config rejection before preparation; independent run byte equality/rescore; fresh-process recovery; JSON/CSV/completion hashes and no overwrite; rehashed wrong scores/provenance rejected; offline CLI and exit codes; path traversal/symlink rejection; byte comparison of all earlier tests/runtime to baseline commit. |
| A01–D05 | All prior classes | 133 | Complete existing storage, records, assembly, checkpoint/crash/concurrency/offline regressions unchanged. |

Mutation tests use development or separately constructed unit fixtures. Held-out manifests are generated/validated for structure and oracle consistency only, never passed to baseline execution for comparative outcomes. CLI and recovery workers install socket-denial audit hooks; the overall runner also records zero attempts. These hooks are verification aids, not an OS-wide security sandbox.

## Manual smoke and reproducibility evidence

Exact smoke/export/rescore commands:

```sh
mkdir -p .local/p2a-20261121
PYTHONPATH=src python3 -m episodic_bench generate --out .local/p2a-20261121/manifest.json
PYTHONPATH=src python3 -m episodic_bench validate --manifest .local/p2a-20261121/manifest.json
PYTHONPATH=src python3 -m episodic_bench run --manifest .local/p2a-20261121/manifest.json --out .local/p2a-20261121/smoke-1 --cases negation-8,recovery-8,overflow-8,unicode-8
PYTHONPATH=src python3 -m episodic_bench run --manifest .local/p2a-20261121/manifest.json --out .local/p2a-20261121/smoke-2 --cases negation-8,recovery-8,overflow-8,unicode-8
PYTHONPATH=src python3 -m episodic_bench score --manifest .local/p2a-20261121/manifest.json --results .local/p2a-20261121/smoke-1/results.json --out .local/p2a-20261121/rescore.json
```

Observed: generation/validation reported 32 cases and the hashes above. Each run reported 16 rows, including 13 applicable pairs and 3 inapplicable pairs. All repetitions were stable; every executed case had split dev. Both results.json files were **byte-identical, 42330 bytes**, with result hash:

```text
170e5e18833bb963fa7b0ba34dfb28dc85dbf5dd5e0fffd3e234e09a2de0360c
```

Rescoring printed `independent rescore verified`. Each run emits results.json, observations.json, metrics.csv, SUMMARY.md and complete.json. Each contains 32 elapsed-time samples (including short inapplicability checks); timing samples are excluded from deterministic result hashes. The two runs are duplicate mechanics checks on four dev cases, not 32 independent tasks or a comparative campaign. No rankings, significance claims or policy optimizations were drawn from these scores.

Recorded environment: Python 3.14.5, SQLite 3.53.4, macOS 27.0.1 arm64, 10 logical CPUs. Git HEAD was the clean baseline SHA above; dirty=true correctly identifies P2A additions. Execution-time working-tree hash was `446d92a67319b9ea84ed9fa7cf46823e883038fe80b302e0dda2ff66c953e95c`. Later report edits change that provenance hash; they do not change frozen code/specification or dataset hashes. Repeated-result identity was verified before those reporting edits under identical provenance. CPU model, physical RAM and filesystem type were not verified; latency samples make no hardware-independent claim.

Fixtures are built before timing; policy adapters and their diagnostic count query are timed; scoring/export/shared recovery are excluded. SQLite and OS caches are warm or uncontrolled after ingestion; no cold-cache or provider-cache assertion is made. Latency remains variable, not artificially normalized into deterministic output. No inference/token/economic accounting is fabricated.

Artifacts live under ignored `.local/p2a-20261121`; nothing was pushed or published. New output paths are required on reruns. An artifact directory is complete only when its completion manifest exists and file hashes match; incomplete runs are not silently overwritten.

## Limitations, unresolved questions and readiness

This is a small synthetic specification testbed, not a representative coding-task distribution. Source/expected declarations can both be wrong; lexical duplicate detection cannot rule out paraphrase leakage. Developers can inspect all templates. Synthetic UUID/time control aids repeatability and does not model unpredictable real IDs or clocks. Scalar declared relevance is a closed-world oracle, not a measure of latent usefulness to an agent.

Native metadata overhead, different applicability, diagnostic instrumentation and the strict irrelevant-evidence penalty limit comparative interpretation. Missing denominator values must remain visible. No matched-length ablation, confidence intervals, power calculation, task-success floor, loss margin, prompt-cache experiment or model generalization study is established. Before P2B, choose its exact campaign scope/endpoints and whether additional independent held-out families are needed; do not infer those choices from smoke rankings.

The harness uses in-process code boundaries rather than hostile-code isolation. Hashes are not signatures. Local output directories are protected against accidental overwrite/traversal/symlinks, not a malicious privileged filesystem owner. Socket audit hooks do not confine arbitrary external subprocesses; the only invoked workers here are controlled local Git/Python operations. Prior-art claims remain unverified. No package installation, wheel build or cross-platform test matrix was attempted.

Full tracked diff and new source/test/specification files were reviewed for oracle flow, eligibility, budget accounting, incomplete artifacts, result hashing and scope. Review strengthened malformed-envelope/result handling and output path checks; corresponding tests pass. Runtime policies were not altered. No unresolved required P2A test failure remains.

**READY for P2B only after separate explicit authorization.** A future campaign must deliberately review the execution guard and frozen protocol; Phase 2A stops here. No paid experiments are authorized by this readiness recommendation.

## Structural verification

Observed: `PASS: 63 text files; 141 local links; 159 test methods; whitespace/fences/narrow secret scan; no temporary test directories`. The narrow scan is supplemental evidence, not a guarantee that every secret format or defect is detectable.

The structural check was also rerun from this documented command after reporting edits:

```sh
python3 - <<'PY'
import ast
from pathlib import Path
import re
import subprocess
files=subprocess.check_output(['git','ls-files','--cached','--others','--exclude-standard'],text=True).splitlines()
links=0
for name in files:
    p=Path(name)
    assert p.suffix in {'.py','.md','.toml','.typed','.json'} or name=='.gitignore',name
    s=p.read_text(encoding='utf-8')
    assert not s or s.endswith('\n'),name
    assert all(line==line.rstrip() for line in s.splitlines()),name
    assert not re.search(r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|\bAKIA[0-9A-Z]{16}\b|\bsk-[A-Za-z0-9]{32,}',s),name
    if p.suffix=='.md':
        assert len(re.findall(r'^```',s,re.M))%2==0,name
        for target in re.findall(r'\[[^\]\n]+\]\(([^)\n]+)\)',s):
            if '://' not in target:
                assert (p.parent/target.split('#')[0]).is_file(),(name,target)
                links+=1
counts={}
for path in Path('tests').glob('test_*.py'):
    for node in ast.parse(path.read_text()).body:
        if isinstance(node,ast.ClassDef) and re.match(r'[ABCDE]\d{2}',node.name):
            counts[node.name[:3]]=sum(isinstance(n,ast.FunctionDef) and n.name.startswith('test_') for n in node.body)
assert sum(counts.values())==159,counts
assert {k:v for k,v in counts.items() if k.startswith('E')}=={'E01':5,'E02':6,'E03':7,'E04':8},counts
for name in subprocess.check_output(['git','ls-files','--others','--exclude-standard'],text=True).splitlines():
    check=subprocess.run(['git','diff','--no-index','--check','/dev/null',name],capture_output=True,text=True)
    assert check.returncode in (0,1) and not check.stdout and not check.stderr,name
subprocess.run(['git','diff','--check'],check=True)
assert not list(Path('.').glob('.p*a-test-*'))
assert not list(Path('.').glob('.p1*-test-*'))
print(f'PASS: {len(files)} text files; {links} local links; 159 test methods; whitespace/fences/narrow secret scan; no temporary test directories')
print(dict(sorted(counts.items())))
PY
```
