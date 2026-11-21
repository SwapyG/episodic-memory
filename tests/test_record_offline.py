from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import subprocess
import sys
import traceback

from episodic_memory import InvalidInput, RecordStore
from record_support import RecordTest


class B06Offline(RecordTest):
    def test_no_payload_or_query_disclosure(self):
        canary='SYNTHETIC_PRIVATE_RECORD_250'
        out,err=io.StringIO(),io.StringIO()
        with redirect_stdout(out),redirect_stderr(err):
            self.store.put_records('alpha',[self.item('one',canary)])
            self.store.retrieve('alpha',canary)
            try:
                self.store.put_records('alpha',[self.item('one',canary)])
            except InvalidInput:
                diagnostic=traceback.format_exc()
            else:
                self.fail('duplicate must fail')
        self.assertEqual(out.getvalue(),'')
        self.assertEqual(err.getvalue(),'')
        self.assertNotIn(canary,diagnostic)

    def test_fresh_process_network_denied_upgrade_and_retrieval(self):
        script='''
import sys
attempts=[]
def deny(event,args):
    if event.startswith('socket.'):
        attempts.append(event)
        raise RuntimeError('network denied')
sys.addaudithook(deny)
from episodic_memory import Store,RecordStore,EventInput,RecordInput,SourceRef,upgrade_to_records
with Store(sys.argv[1]) as store:
    store.create_project('p','synthetic')
    store.create_episode('p','e')
    event=store.append_events('p','e',[EventInput('one','note','Do not exceed 250 ms.')]).events[0]
upgrade_to_records(sys.argv[1])
with RecordStore(sys.argv[1]) as store:
    store.put_records('p',[RecordInput('r','requirement',event.payload,(SourceRef(event.event_id),),polarity='negated')])
    match=store.retrieve('p','250')[0]
    assert match.record.text == 'Do not exceed 250 ms.'
    assert match.record.polarity == 'negated'
    store.check_integrity()
assert not attempts,attempts
print('offline records/upgrade/FTS OK; network attempts=0')
'''
        result=subprocess.run([sys.executable,'-c',script,str(self.path.parent/'offline.db')],capture_output=True,text=True,timeout=15)
        self.assertEqual(result.returncode,0,result.stderr)
        self.assertEqual(result.stdout.strip(),'offline records/upgrade/FTS OK; network attempts=0')

    def test_no_p1c_or_p1d_and_original_tests_unchanged(self):
        for name in ('assemble_context','checkpoint','resume'):
            self.assertFalse(hasattr(RecordStore,name))
        paths=['tests/test_foundation.py','tests/test_transactions.py','tests/test_offline.py','tests/support.py','tests/run_offline.py']
        for path in paths:
            original=subprocess.check_output(['git','show','2237883:'+path])
            self.assertEqual(Path(path).read_bytes(),original,path)
