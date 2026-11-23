"""Evaluator-owned tests. Run only after parent checks trusted source registration."""
import copy
import csv
import io
import json
from pathlib import Path
import random
import resource
import sys
import unittest


def deny(event,args):
    if event.startswith('socket.') or event in ('subprocess.Popen','os.system','os.posix_spawn'):
        raise RuntimeError('external execution disabled')


def tests(task):
    class Behavioral(unittest.TestCase):
        def test_maintenance(self):
            rng=random.Random(73021)
            if task=='csv_export':
                from writer import export_rows
                for i in range(50):
                    s=rng.choice(['',' ','\t','\r\n'])+rng.choice('=+-@')+str(rng.randrange(10000))
                    row={'z':s,'a':-i}; columns=['z','a']; old=copy.deepcopy((row,columns))
                    result=list(csv.reader(io.StringIO(export_rows([row],columns,spreadsheet=True))))
                    self.assertEqual(result,[columns,["'"+s,str(-i)]])
                    self.assertEqual((list(row.items()),columns),(list(old[0].items()),old[1]))
                    self.assertEqual(list(csv.reader(io.StringIO(export_rows([row],columns))))[1],[s,str(-i)])
                for s in ('hello','é,文','',"'already",'quote"value'):
                    self.assertEqual(list(csv.reader(io.StringIO(export_rows([{'x':s}],['x'],True))))[1],[s])
                # Partitioning rows must not affect serialized data; headers appear once.
                rows=[{'x':i} for i in range(10)]
                self.assertEqual(export_rows(rows,['x']),export_rows(rows[:5],['x'])+export_rows(rows[5:],['x']).split('\n',1)[1])
            elif task=='cache_capacity':
                from service import create,fetch_many
                for invalid in (0,-1,True,1.5):
                    with self.assertRaises(ValueError):create(lambda:0,invalid)
                for cap in (1,2,5):
                    now=[0]; c=create(lambda:now[0],cap); model={}
                    for step in range(100):
                        now[0]+=rng.choice([0,1]); key=str(rng.randrange(7))
                        if rng.randrange(2):
                            ttl=rng.randrange(1,5)
                            model={k:v for k,v in model.items() if v[1]>now[0]}
                            model.pop(key,None);model[key]=(step,now[0]+ttl)
                            while len(model)>cap:del model[next(iter(model))]
                            c.put(key,step,ttl)
                        else:
                            entry=model.pop(key,None)
                            if entry and entry[1]>now[0]:model[key]=entry;expected=entry[0]
                            else:expected=None
                            self.assertEqual(c.get(key),expected)
                now=[0];c=create(lambda:now[0],2);c.put('a',1,2);c.put('b',2,9)
                self.assertEqual(fetch_many(c,['a']),[1]);c.put('c',3,9)
                self.assertIsNone(c.get('b'));now[0]=2;self.assertIsNone(c.get('a'))
            else:
                from service import create,reserve_batch
                for i in range(40):
                    n=rng.randrange(5,100); s=create({'b':n,'a':n}); items=[('b',2),('a',1),('b',1)]
                    original=copy.deepcopy(items);result=reserve_batch(s,'txn',items)
                    self.assertEqual(result,{'b':n-3,'a':n-1});self.assertEqual(items,original)
                    self.assertEqual(list(s.snapshot()),['b','a'])
                    self.assertEqual(reserve_batch(s,'txn',[('a',1),('b',3)]),result)
                    with self.assertRaises(ValueError):reserve_batch(s,'txn',[('a',2)])
                    with self.assertRaises(ValueError):reserve_batch(s,'bad',[('b',1),('a',n+1)])
                    self.assertEqual(s.snapshot(),result)
                    # A failed transaction ID must be reusable after a corrected request.
                    reserve_batch(s,'bad',[('a',1)]);self.assertEqual(s.snapshot()['a'],n-2)
                for amount in (0,-1,True,1.5):
                    with self.assertRaises(ValueError):reserve_batch(create({'a':10}),'x',[('a',amount)])
                for transaction in ('',None,1):
                    with self.assertRaises(ValueError):reserve_batch(create({'a':10}),transaction,[('a',1)])
    return Behavioral


def main():
    task,repo=sys.argv[1:]
    resource.setrlimit(resource.RLIMIT_CPU,(3,3))
    resource.setrlimit(resource.RLIMIT_FSIZE,(1024*1024,1024*1024))
    sys.dont_write_bytecode=True
    sys.path.insert(0,repo)
    sys.addaudithook(deny)
    # Public tests run first against the actual candidate modules.
    suite=unittest.defaultTestLoader.discover(repo,pattern='test_public.py')
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(tests(task)))
    result=unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    print(json.dumps({'version':1,'tests':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),
                      'passed':result.wasSuccessful()},sort_keys=True))


if __name__=='__main__':main()
