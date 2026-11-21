"""Fresh-process recovery probe; no oracle is supplied to this process."""
import json
import sys


def main():
    sys.addaudithook(lambda event,args: (_ for _ in ()).throw(RuntimeError('network disabled')) if event.startswith('socket.') else None)
    from episodic_memory import CheckpointStore
    with CheckpointStore(sys.argv[1]) as store:
        result = store.resume(sys.argv[2],sys.argv[3],sys.argv[4])
        if result.next_cursor is not None:
            raise RuntimeError('unexpected recovery probe pagination')
        print(json.dumps({'pending_steps':list(result.checkpoint.pending_steps), 'caller_state':result.checkpoint.caller_state,
                          'later_payloads':[e.payload for e in result.events], 'generation':result.checkpoint.generation,
                          'boundary':result.checkpoint.last_sequence,'later_sequences':[e.sequence for e in result.events]},sort_keys=True))


if __name__ == '__main__':
    main()
