"""Fresh-process oracle for registered synthetic programs, never arbitrary patches."""

import ast
import builtins
import copy
import json
import resource
import sys

NETWORK_ATTEMPTS = []


def deny(event, args):
    if event.startswith('socket.') or event in ('subprocess.Popen','os.system','os.posix_spawn'):
        NETWORK_ATTEMPTS.append(event)
        raise RuntimeError('external operation disabled')


sys.addaudithook(deny)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (2,2))
    resource.setrlimit(resource.RLIMIT_FSIZE, (1024*1024,1024*1024))
    resource.setrlimit(resource.RLIMIT_NOFILE, (32,32))
    if sys.argv[1:] == ['--network-probe']:
        try:
            sys.audit('socket.connect', None, ('synthetic.invalid',0))
        except RuntimeError:
            print(json.dumps({'denied':len(NETWORK_ATTEMPTS)}))
            return
    raw = sys.stdin.buffer.read(1024*1024+1)
    if len(raw) > 1024*1024:
        raise ValueError()
    request = json.loads(raw)
    tree = ast.parse(request['code'])
    forbidden = (ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.ClassDef,ast.With,ast.AsyncWith)
    for node in ast.walk(tree):
        if isinstance(node,forbidden):
            raise ValueError()
        if isinstance(node,(ast.Name,ast.Attribute)):
            name = node.id if isinstance(node,ast.Name) else node.attr
            if name.startswith('_'):
                raise ValueError()
    safe = {name:getattr(builtins,name) for name in
            ('abs','sum','sorted','len','max','min','range','enumerate','zip','set','dict','list','tuple','int','str','any','all','isinstance','ValueError')}
    namespace = {'__builtins__':safe}
    exec(compile(tree,'<registered-fixture>','exec'),namespace)
    results = []
    for test in request['tests']:
        value = copy.deepcopy(test['input'])
        before = copy.deepcopy(value)
        error = False
        try:
            actual = namespace['run'](value)
        except ValueError:
            actual = None; error = True
        except Exception:
            results.append({'functional':False,'immutable':json.dumps(value, sort_keys=True) == json.dumps(before, sort_keys=True)}); continue
        results.append({'functional':error == test['error'] and (error or json.dumps(actual, sort_keys=True) == json.dumps(test['expected'], sort_keys=True)),
                        'immutable':json.dumps(value, sort_keys=True) == json.dumps(before, sort_keys=True)})
    print(json.dumps({'format':1,'checks':results,'network_attempts':len(NETWORK_ATTEMPTS)},sort_keys=True))


if __name__ == '__main__':
    try:
        main()
    except Exception:
        print('{"error":"invalid worker input or execution"}')
        sys.exit(2)
