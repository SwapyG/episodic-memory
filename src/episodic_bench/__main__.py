"""Offline CLI. Exit 2 usage, 3 manifest, 4 configuration, 5 artifact/runtime."""

import argparse
import json
from pathlib import Path
import sys
import subprocess

from episodic_memory import MemoryRuntimeError

from . import ArtifactError, BenchmarkError, ConfigurationError, ManifestError


def main(argv=None):
    def deny(event,args):
        if event.startswith('socket.'):
            raise ArtifactError('network use is prohibited')
    sys.addaudithook(deny)
    parser = argparse.ArgumentParser(description='Phase 2A offline smoke harness; held-out execution disabled')
    commands = parser.add_subparsers(dest='command',required=True)
    generate_parser = commands.add_parser('generate'); generate_parser.add_argument('--out',required=True)
    validate_parser = commands.add_parser('validate'); validate_parser.add_argument('--manifest',required=True)
    run_parser = commands.add_parser('run')
    run_parser.add_argument('--manifest',required=True); run_parser.add_argument('--out',required=True)
    run_parser.add_argument('--cases',required=True); run_parser.add_argument('--baselines',default='B0,B1,B2,B3')
    run_parser.add_argument('--split',default='dev'); run_parser.add_argument('--repetitions',type=int,default=2)
    run_parser.add_argument('--seed',type=int,default=0)
    score_parser = commands.add_parser('score'); score_parser.add_argument('--manifest',required=True)
    score_parser.add_argument('--results',required=True); score_parser.add_argument('--out',required=True)
    args = parser.parse_args(argv)
    from .fixtures import generate
    from .manifest import validate
    from .runner import Configuration, destination, export, load, rescore, run, verify_freeze, write_new
    try:
        if args.command == 'generate':
            manifest = validate(generate()); write_new(args.out,manifest)
            print(json.dumps({'dataset_hash':manifest['hash'],'cases':len(manifest['cases'])},sort_keys=True))
        elif args.command == 'validate':
            manifest = validate(load(args.manifest)); protocol = verify_freeze(manifest)
            print(json.dumps({'valid':True,'dataset_hash':manifest['hash'],'protocol_hash':protocol,'cases':len(manifest['cases'])},sort_keys=True))
        elif args.command == 'run':
            output = destination(args.out)
            if output.exists():
                raise ArtifactError('result directory already exists')
            config = Configuration(tuple(args.cases.split(',')),tuple(args.baselines.split(',')),args.split,args.repetitions,args.seed)
            result, observations = run(load(args.manifest),config)
            export(output,result,observations)
            print(json.dumps({'result_hash':result['hash'],'rows':len(result['rows']),'agent_task_success':'NOT_MEASURED'},sort_keys=True))
        else:
            summary = rescore(load(args.manifest),load(args.results)); write_new(args.out,summary)
            print('independent rescore verified')
        return 0
    except BenchmarkError as error:
        print(type(error).__name__+': '+str(error),file=sys.stderr)
        return 3 if isinstance(error,ManifestError) else 4 if isinstance(error,ConfigurationError) else 5
    except (OSError,ValueError,TypeError,KeyError,MemoryRuntimeError,subprocess.SubprocessError):
        print('ArtifactError: malformed input or local I/O failure',file=sys.stderr)
        return 5


if __name__ == '__main__':
    raise SystemExit(main())
