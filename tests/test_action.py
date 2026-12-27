import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from integrations.inventory import run
from io import StringIO

SCRIPT = Path(__file__).resolve().parents[1] / 'integrations' / 'inventory.py'


class InventoryActionTest(unittest.TestCase):
    def test_run_from_untrusted_checkout(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp)
            root = parent / 'some project'
            root.mkdir()
            (root / 'README.md').write_text('private note')
            (root / 'test_hidden_name.py').touch()
            (root / 'openmaintainer.py').write_text('raise RuntimeError()')
            (root / 'sitecustomize.py').write_text('raise RuntimeError()')
            (root / 'node_modules').mkdir()
            (root / 'node_modules' / 'test_skip.py').touch()
            env = dict(os.environ, GITHUB_WORKSPACE=str(root), GITHUB_OUTPUT=str(parent/'out'),
                       GITHUB_STEP_SUMMARY=str(parent/'summary'), PYTHONPATH=str(root))
            result = subprocess.run([sys.executable, '-I', '-S', '-B', str(SCRIPT)],
                                    env=env, cwd=root, check=True, capture_output=True)
            self.assertEqual(result.stdout, b'')
            self.assertEqual((parent/'out').read_text(), 'files=4\ntest-files=1\npartial=false\n')
            summary = (parent/'summary').read_text(encoding='utf-8')
            self.assertIn('README | Yes', summary)
            for token in ['private note', 'hidden_name', str(root)]:
                self.assertNotIn(token, summary)

    def test_partial_is_explicit(self):
        with patch('integrations.inventory.inspect_repository', return_value=dict(
                truncated=False, unreadable_entries=1, files=0, test_files_detected=0, root_documents={})):
            out, summary = StringIO(), StringIO()
            run(Path('.'), out, summary)
            self.assertIn('partial=true', out.getvalue())
            self.assertIn('Partial inventory', summary.getvalue())
