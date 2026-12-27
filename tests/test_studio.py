"""Only synthetic fixtures. No GitHub access in the test suite."""
import base64
from contextlib import redirect_stderr
from io import StringIO
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from openmaintainer.cli import main
from openmaintainer.public_repo import public_project
from openmaintainer.studio import MAX_SIZE,inspect_local

ROOT=Path(__file__).resolve().parents[1]
DEMO=ROOT/'examples/studio'


class ProjectTests(unittest.TestCase):
    def setUp(self):
        folder=tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path=Path(folder.name).resolve()

    def test_inventory_reads_no_contents(self):
        with patch.object(Path,'open',side_effect=AssertionError):
            data=inspect_local(DEMO)
        self.assertEqual(data['read'],0)
        self.assertTrue(data['markers']['readme'])

    def test_does_not_execute(self):
        (self.path/'a.py').write_text('raise RuntimeError()\ndef f(): return 1\n')
        self.assertEqual(len(inspect_local(self.path,source=True)['symbols']),1)

    def test_anonymous(self):
        s=json.dumps(inspect_local(DEMO,source=True))
        self.assertNotIn('clamp_score',s)
        self.assertNotIn('metrics',s)
        self.assertNotIn('101',s)

    def test_no_symbols_without_consent(self):
        for params in [dict(symbols=True),dict(examples=True),dict(examples=True,source=True)]:
            with self.assertRaises(ValueError):
                inspect_local(DEMO,**params)

    def test_allowed_names(self):
        report=inspect_local(DEMO,source=True,symbols=True)
        self.assertEqual(report['symbols'][0]['name'],'clamp_score')
        self.assertEqual(report['symbols'][0]['cases'],[])

    def test_contracts(self):
        report=inspect_local(DEMO,source=True,symbols=True,examples=True)
        self.assertEqual(report['symbols'][0]['cases'],[[[-1],0],[[42],42],[[101],100]])
        self.assertEqual(report['symbols'][1]['params'],6)

    def test_nonliteral_examples_are_ignored(self):
        (self.path/'maths.py').write_text('def a(x):\n    """Return x.\n\n    >>> a(print(12))\n    12\n    >>> a(3)\n    other()\n    """\n')
        self.assertFalse(inspect_local(self.path,source=True,symbols=True,examples=True)['symbols'][0]['cases'])

    def test_invalid_or_too_large(self):
        (self.path/'broken.py').write_bytes(b'not valid syntax (')
        (self.path/'large.py').write_bytes(b'a'*(MAX_SIZE+1))
        x=inspect_local(self.path,source=True)
        self.assertEqual((x['partial'],x['read'],x['errors']),(True,1,1))

    def test_private_folders(self):
        for name in ['.local/secret.py','private/data.py','settings.py','token.py','app_config.py','vendor/a.py']:
            p=self.path/name
            p.parent.mkdir(exist_ok=True)
            p.write_text('def f():pass')
        self.assertEqual(inspect_local(self.path,source=True)['read'],0)

    def test_symlinks(self):
        alias=self.path/'alias.py'
        try:
            alias.symlink_to(DEMO/'metrics.py')
        except OSError:
            self.skipTest('no symlinks')
        self.assertEqual(inspect_local(self.path,source=True)['read'],0)

    def test_dashboard_refuses_overwrite(self):
        path=self.path/'app.html'
        self.assertEqual(main(['dashboard',str(path)]),0)
        self.assertEqual(path.read_bytes(),(ROOT/'OpenMaintainer.html').read_bytes())
        path.write_text('original')
        with redirect_stderr(StringIO()):
            self.assertEqual(main(['dashboard',str(path)]),2)
        self.assertEqual(path.read_text(),'original')

    def test_no_implicit_network(self):
        with patch('openmaintainer.public_repo.public_project') as read,redirect_stderr(StringIO()):
            with self.assertRaises(SystemExit):
                main(['github','example/fixture'])
            read.assert_not_called()

    def test_cli_json(self):
        raw=subprocess.check_output([sys.executable,'-m','openmaintainer','studio',str(DEMO),'--source'],cwd=ROOT)
        self.assertEqual(json.loads(raw)['schema'],'openmaintainer/2.1')


class PublicTests(unittest.TestCase):
    def setUp(self):
        self.calls=[]
        self.code=b'def report(x): return x\n'
        self.sha='a'*40

    def read(self,path):
        self.calls.append(path)
        if path=='example/fixture':return {'private':False}
        if path.endswith('/commits/HEAD'):return {'sha':self.sha,'commit':{'tree':{'sha':self.sha}}}
        if '/git/trees/' in path:
            return {'truncated':False,'tree':[{'mode':mode,'path':name,'sha':self.sha,'size':len(self.code)} for name,mode in [('a.py','100644'),('b.py','120000'),('secrets.py','100644')]]}
        if '/git/blobs/' in path:return {'content':base64.b64encode(self.code).decode(),'encoding':'base64'}
        if '/commits?' in path:return [{'commit':{'message':'feat: fixture\n\nnot copied'}}]
        raise AssertionError

    def test_public_inventory(self):
        result=public_project('example/fixture',fetch=self.read)
        self.assertEqual(result['files'],1)
        self.assertEqual(len(self.calls),3)
        self.assertFalse(result['changes'])

    def test_pinned_source(self):
        x=public_project('example/fixture',source=True,subjects=True,fetch=self.read)
        self.assertEqual(x['read'],1)
        self.assertEqual(x['changes'],['feat: fixture'])
        self.assertEqual(x['symbols'][0]['name'],'')
        self.assertIn('sha='+self.sha,self.calls[-1])

    def test_private_refused(self):
        with self.assertRaises(ValueError):
            public_project('example/fixture',fetch=lambda _: {'private':True})

    def test_bad_names(self):
        for s in ['owner','a/b/c','a/.','a/b?x','https://example.com/x/y']:
            with self.assertRaises(ValueError):
                public_project(s,fetch=self.read)
        self.assertFalse(self.calls)

    def test_redirect_not_followed(self):
        from openmaintainer.public_repo import NoRedirect
        self.assertIsNone(NoRedirect().redirect_request())
