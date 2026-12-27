from pathlib import Path
import json
import subprocess
import sys
import unittest
from openmaintainer.review import compare, load_snapshot, snapshot, stamp

EX = Path(__file__).resolve().parents[1]/'examples'


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.a, self.b = [load_snapshot((EX/f'{n}.json').read_bytes()) for n in ('before','after')]

    def test_absent_not_closed(self):
        view=compare(self.a,self.b)
        self.assertEqual(view['absent'],1)
        self.assertEqual(sum(r['change']=='closed' for r in view['rows']),2)

    def test_categories(self):
        self.assertEqual([r['change'] for r in compare(self.a,self.b)['rows']],
                         ['new','reopened','unchanged','unchanged','updated','closed','closed','new','first_seen'])

    def test_no_order_dependency(self):
        self.a['issues'].reverse()
        self.assertEqual(compare(self.a,self.b)['rows'][1]['change'],'reopened')

    def test_inclusive_threshold(self):
        self.assertTrue(compare(self.a,self.b,34)['rows'][2]['stale'])
        self.assertFalse(compare(self.a,self.b,35)['rows'][2]['stale'])
        self.assertFalse(compare(self.a,self.b,1)['rows'][5]['stale'])

    def test_invalid_threshold(self):
        for n in [0,366,True]:
            with self.assertRaises(ValueError):compare(self.a,self.b,n)

    def test_chronology(self):
        with self.assertRaises(ValueError):compare(self.b,self.a)
        self.b['issues'][1]['updatedAt']='2026-02-12T00:00:00Z'
        with self.assertRaises(ValueError):compare(self.a,self.b)

    def test_different_project(self):
        self.a['project']='another'
        with self.assertRaises(ValueError):compare(self.a,self.b)

    def test_duplicate(self):
        self.b['issues']*=2
        with self.assertRaises(ValueError):load_snapshot(json.dumps(self.b).encode())

    def test_timestamp_errors(self):
        for v in [None,'','2026-02-30T00:00:00Z','2026-02-10']:
            with self.assertRaises(ValueError):stamp(v)

    def test_drop_unneeded_metadata(self):
        self.a['issues'][0]['user']='PRIVATE_MARKER'
        self.assertNotIn('PRIVATE_MARKER',json.dumps(load_snapshot(json.dumps(self.a).encode())))

    def test_invalid_rows(self):
        for extra in [dict(state='done'),dict(pull_request={}),dict(number=True),dict(number=-1),dict(title='')]:
            with self.assertRaises(ValueError):
                snapshot([dict(self.a['issues'][0],**extra)],'demo',self.a['capturedAt'])

    def test_cli_redaction(self):
        result=subprocess.check_output([sys.executable,'-m','openmaintainer','compare',
            str(EX/'before.json'),str(EX/'after.json')],cwd=EX.parent)
        self.assertEqual(json.loads(result),compare(self.a,self.b))
        for key in [b'demo',b'number',b'title',b'body',b'2026']:
            self.assertNotIn(key,result)

    def test_cli_round_trip(self):
        out=subprocess.check_output([sys.executable,'-m','openmaintainer','snapshot','-',
            '--project','demo','--at',self.a['capturedAt']],input=json.dumps(self.a['issues']).encode(),cwd=EX.parent)
        self.assertEqual(json.loads(out),self.a)
