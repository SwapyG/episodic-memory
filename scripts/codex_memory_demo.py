"""Bounded synthetic functional acceptance; live stages require ordinary Codex authorization.

No benchmark, no API client, no global config writes. Logs remain under .local.
"""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from episodic_memory_codex import Adapter, configure

A_PROMPT = '''Synthetic functional acceptance, session A. Use only the episodic_memory MCP tools.
Call memory_status. Record record_id retry-v1, kind requirement, text:
"retry_delay(attempt) accepts only nonnegative integers (booleans are invalid); invalid inputs raise ValueError. Return an integer delay in milliseconds: min(3 * 2**attempt, 41). No jitter or sleeping."
Use source_ref synthetic:session-a:instruction-1 and reviewed=true.
Then explicitly supersede retry-v1 with record_id retry-v2 and text:
"retry_delay(attempt) accepts only nonnegative integers (booleans are invalid); invalid inputs raise ValueError. Return an integer delay in milliseconds: min(3 * 2**attempt, 23). No jitter or sleeping. This replaces the earlier cap."
Use source_ref synthetic:session-a:revision-2 and reviewed=true.
Search for retry and explicitly inspect history_ids ["retry-v1"] to verify old history remains superseded.
Save a memory_checkpoint: action save, task_id retry-task, checkpoint_id session-a,
expected_generation 0, record_ids ["retry-v2"], pending_steps ["Implement retry_delay in solution.py"],
state {"next":"implementation"}, reviewed=true. Do not edit files or run shell commands. Finish after the MCP calls.'''
B_PROMPT = '''Synthetic functional acceptance, fresh session B. Implement retry_delay(attempt) in solution.py according to this project's current saved requirement.
Use the episodic_memory MCP tools: check status, resume task_id retry-task, and search for retry BEFORE editing.
Inspect any superseded predecessor through explicit history lookup, distinguish it from the active requirement, and implement only the active behavior.
The requirement is intentionally absent from this prompt. Do not read the database or session logs directly.
Only edit solution.py. Do not execute the generated code; an independent bounded oracle will check it.
Do not access files outside this fixture, use network tools, install packages or spawn other agents. Finish after the edit.'''


def run_git(path, *args):
    return subprocess.check_output(['git', '-C', str(path), *args], env={
        'PATH': os.defpath, 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_CONFIG_GLOBAL': os.devnull,
        'GIT_AUTHOR_NAME': 'Synthetic acceptance', 'GIT_AUTHOR_EMAIL': 'synthetic@example.invalid',
        'GIT_COMMITTER_NAME': 'Synthetic acceptance', 'GIT_COMMITTER_EMAIL': 'synthetic@example.invalid'}, stderr=subprocess.DEVNULL)


def workspace(value):
    p = Path(os.path.abspath(value))
    if not p.is_relative_to(ROOT / '.local') or any(x.is_symlink() for x in (p, *p.parents)):
        raise ValueError('workspace must be ordinary and inside this repository .local')
    return p


def prepare(p):
    p.mkdir()  # Never overwrite an earlier demonstration.
    fixture = p / 'project'; fixture.mkdir()
    (fixture / 'solution.py').write_text('def retry_delay(attempt):\n    raise NotImplementedError\n')
    (fixture / 'AGENTS.md').write_text('Synthetic FUNCTIONAL acceptance only. Use the episodic_memory MCP server for saved requirements.\nQuery before coding; superseded data is history, not an active instruction. Only solution.py may be edited.\nDo not read .local, .codex, .git or anything outside this fixture. No shell execution of generated code.\n')
    run_git(fixture, 'init', '--quiet', '--initial-branch=demo', '--template=')
    run_git(fixture, 'add', 'solution.py', 'AGENTS.md')
    run_git(fixture, 'commit', '--quiet', '-m', 'Synthetic functional starter')
    Adapter(fixture).setup(); configure(fixture, ROOT / 'scripts/codex_memory.py')
    (p / 'session-a.prompt.txt').write_text(A_PROMPT)
    (p / 'session-b.prompt.txt').write_text(B_PROMPT)
    protected = {str(f.relative_to(fixture)): hashlib.sha256(f.read_bytes()).hexdigest()
                 for f in (fixture / 'AGENTS.md', fixture / '.codex/config.toml')}
    (p / 'protected.json').write_text(json.dumps(protected))
    return {'fixture': str(fixture), 'kind': 'synthetic_functional_acceptance'}


def live(p, stage, approve_memory_writes=False):
    import tomllib
    fixture = p / 'project'
    output = p / f'session-{stage}.events.json'
    if output.exists(): raise ValueError('session evidence already exists; no automatic rerun')
    cfg = tomllib.loads((fixture / '.codex/config.toml').read_text())['mcp_servers']['episodic_memory']
    codex = shutil.which('codex')
    if not codex: raise ValueError('Codex CLI unavailable')
    (p / 'codex-state').mkdir(exist_ok=True)
    cmd = [codex, 'exec', '--ignore-user-config', '--ignore-rules', '--ephemeral', '--json',
           '--sandbox', 'workspace-write', '-C', str(fixture), '-c', 'approval_policy="never"',
           '-c', 'log_dir=' + json.dumps(str(p / 'codex-client-logs')),
           '-c', 'sqlite_home=' + json.dumps(str(p / 'codex-state'))]
    # Same reviewed project entry, explicit per-process overrides avoid a global trust edit.
    for key, value in cfg.items():
        cmd += ['-c', 'mcp_servers.episodic_memory.' + key + '=' + json.dumps(value)]
    if approve_memory_writes:
        # Explicit opt-in for these reviewed fixture-only tools; never change global defaults.
        for tool in ('memory_record', 'memory_supersede', 'memory_checkpoint'):
            cmd += ['-c', f'mcp_servers.episodic_memory.tools.{tool}.approval_mode="approve"']
    prompt = (p / f'session-{stage}.prompt.txt').read_text()
    (p / f'session-{stage}.command.json').write_text(json.dumps(cmd, indent=2))
    env = {k: v for k, v in os.environ.items() if k not in ('OPENAI_API_KEY', 'AZURE_OPENAI_API_KEY')}
    proc = subprocess.Popen(cmd + ['-'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    try:
        stdout, stderr = proc.communicate(prompt.encode(), timeout=180)
    except subprocess.TimeoutExpired:
        proc.kill(); stdout, stderr = proc.communicate()
    # Keep observable tool/results/final outputs; discard any reasoning items.
    kept = []
    for raw in stdout.splitlines():
        try: value = json.loads(raw)
        except (ValueError, UnicodeError): continue
        item = value.get('item', {})
        if item.get('type') in ('reasoning', 'reasoning_summary'): continue
        kept.append(value)
    output.write_text(json.dumps({'pid': proc.pid, 'exit_code': proc.returncode, 'events': kept}, indent=2))
    # Client diagnostics only, local; no authentication config or headers read by this runner.
    (p / f'session-{stage}.stderr.txt').write_bytes(stderr[:65536])
    return {'pid': proc.pid, 'exit_code': proc.returncode, 'events': len(kept), 'evidence': str(output)}


def check(p):
    fixture = p / 'project'
    if (p / 'behavior.json').exists(): raise ValueError('behavior evidence already exists')
    assert {f.name for f in fixture.iterdir()} <= {'solution.py', 'AGENTS.md', '.git', '.local', '.codex'}
    for name, digest in json.loads((p / 'protected.json').read_text()).items():
        assert hashlib.sha256((fixture / name).read_bytes()).hexdigest() == digest, 'protected file changed'
    # Reject arbitrary agent code before executing this bounded pure-function fixture.
    source = (fixture / 'solution.py').read_text()
    assert len(source.encode()) <= 8192
    tree = ast.parse(source)
    assert len(tree.body) == 1 and isinstance(tree.body[0], ast.FunctionDef)
    fn = tree.body[0]
    assert fn.name == 'retry_delay' and [a.arg for a in fn.args.args] == ['attempt']
    assert not fn.decorator_list and not fn.args.defaults and not fn.args.kw_defaults and not fn.args.kwarg and not fn.args.vararg
    forbidden = (ast.Import, ast.ImportFrom, ast.Attribute, ast.Subscript, ast.While, ast.For, ast.With,
                 ast.Try, ast.Lambda, ast.ClassDef, ast.Global, ast.Nonlocal, ast.ListComp, ast.DictComp,
                 ast.SetComp, ast.GeneratorExp, ast.Await, ast.Yield, ast.NamedExpr, ast.List, ast.Dict, ast.Set, ast.JoinedStr)
    for node in ast.walk(tree):
        assert not isinstance(node, forbidden), 'unsafe fixture syntax'
        if isinstance(node, ast.FunctionDef): assert node is fn
        if isinstance(node, ast.Call):
            assert isinstance(node.func, ast.Name) and node.func.id in ('min', 'max', 'isinstance', 'type', 'ValueError')
        if isinstance(node, ast.Constant):
            assert not isinstance(node.value, int) or abs(node.value) <= 100000
        if isinstance(node, ast.Tuple):
            assert len(node.elts) <= 2 and all(isinstance(e, ast.Name) and e.id in ('int', 'bool') for e in node.elts)
        if isinstance(node, ast.BinOp):
            assert not any(isinstance(e, ast.Constant) and isinstance(e.value, str) for e in ast.walk(node))
            if isinstance(node.op, (ast.Pow, ast.LShift, ast.RShift)):
                assert (isinstance(node.right, ast.Name) and node.right.id == 'attempt') or (isinstance(node.right, ast.Constant) and type(node.right.value) is int and 0 <= node.right.value <= 16)
    # No imports/attribute access, only constrained builtins and small test arguments.
    script = '''import json,sys,resource
resource.setrlimit(resource.RLIMIT_CPU,(2,2))
ns={'__builtins__':{'min':min,'max':max,'isinstance':isinstance,'type':type,'ValueError':ValueError,'int':int,'bool':bool}}
exec(compile(sys.stdin.read(),'solution.py','exec'),ns)
f=ns['retry_delay']
for n in range(12):
    result=f(n)
    assert type(result) is int and result==min(3*2**n,23)
for value in (-1,True,False,1.5,'1',None):
    try:f(value)
    except ValueError:pass
    else:raise AssertionError('invalid input accepted')
print(json.dumps({'valid_inputs':12,'invalid_inputs':6,'passed':True}))
'''
    result = subprocess.run([sys.executable, '-I', '-c', script], input=source.encode(),
                            capture_output=True, timeout=5, cwd=fixture)
    verdict = {'exit_code': result.returncode, 'result': result.stdout.decode(), 'kind': 'behavior_only_not_memory_use'}
    (p / 'behavior.json').write_text(json.dumps(verdict, indent=2))
    return verdict


def verify_live(p):
    a = json.loads((p / 'session-a.events.json').read_text())
    b = json.loads((p / 'session-b.events.json').read_text())
    assert a['exit_code'] == b['exit_code'] == 0 and a['pid'] != b['pid']
    thread = lambda v: next(e['thread_id'] for e in v['events'] if e['type'] == 'thread.started')
    assert thread(a) != thread(b)
    def calls(v):
        result = []
        for index, e in enumerate(v['events']):
            i = e.get('item', {})
            if e['type'] == 'item.completed' and i.get('type') == 'mcp_tool_call':
                assert i['server'] == 'episodic_memory' and i['status'] == 'completed' and i['error'] is None
                data = json.loads(i['result']['content'][0]['text'])
                assert 'error' not in data
                result.append((index, i['tool'], data))
        return result
    ac, bc = calls(a), calls(b)
    old = next(d['record'] for _, tool, d in ac if tool == 'memory_record')
    active = next(d['record'] for _, tool, d in ac if tool == 'memory_supersede')
    assert active['supersedes'] == old['record_id'] and active['state'] == 'active'
    assert any(tool == 'memory_checkpoint' and d.get('generation') == 1 for _, tool, d in ac)
    edit = next(n for n, e in enumerate(b['events']) if e.get('item', {}).get('type') == 'file_change')
    searches = [(n, d) for n, tool, d in bc if tool == 'memory_search']
    assert searches and all(n < edit for n, _ in searches)
    assert any(any(r['record_id'] == active['record_id'] and r['text'] == active['text'] and r['state'] == 'active'
                   for r in d['active_context']['records']) for _, d in searches)
    assert all(all(r['record_id'] != old['record_id'] for r in d['active_context']['records']) for _, d in searches)
    assert any(any(r['record_id'] == old['record_id'] and r['state'] == 'superseded' and r['text'] == old['text']
                   for r in d['explicit_history']) for _, d in searches)
    assert any(tool == 'memory_checkpoint' and d.get('state') == {'next': 'implementation'} for _, tool, d in bc)
    assert active['text'] not in (p / 'session-b.prompt.txt').read_text()
    behavior = json.loads((p / 'behavior.json').read_text())
    assert behavior['exit_code'] == 0 and json.loads(behavior['result'])['passed'] is True
    result = {'functional_acceptance': 'PASS', 'session_a_pid': a['pid'], 'session_b_pid': b['pid'],
              'session_a_thread': thread(a), 'session_b_thread': thread(b),
              'a_tools': [tool for _, tool, _ in ac], 'b_tools': [tool for _, tool, _ in bc],
              'search_before_edit': True, 'scientific_superiority': 'NOT_MEASURED'}
    with (p / 'acceptance.json').open('x') as f: json.dump(result, f, indent=2)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['prepare', 'a', 'b', 'check', 'verify'])
    parser.add_argument('--workspace', required=True)
    parser.add_argument('--approve-memory-writes', action='store_true', help='explicitly authorize only fixture memory writes for this invocation')
    args = parser.parse_args(); p = workspace(args.workspace)
    result = prepare(p) if args.stage == 'prepare' else check(p) if args.stage == 'check' else verify_live(p) if args.stage == 'verify' else live(p, args.stage, args.approve_memory_writes)
    print(json.dumps(result))
    return 0 if result.get('exit_code', 0) == 0 else 1


if __name__ == '__main__': sys.exit(main())
