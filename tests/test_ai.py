import json
from pathlib import Path
import subprocess
import sys
import unittest

from openmaintainer.local_ai import suggest
from openmaintainer.batch import triage_batch
from openmaintainer.report import markdown_report

ROOT = Path(__file__).resolve().parents[1]
SAMPLE = (ROOT/'examples/ai-queue.json').read_bytes()


class LocalAITests(unittest.TestCase):
    def test_advisory_only(self):
        plain = triage_batch(SAMPLE)
        assisted = triage_batch(SAMPLE, ai=True)
        predictions = assisted.pop('ai_suggestions')
        self.assertEqual(plain, assisted)
        self.assertEqual(predictions, [
            {'row':1,'category':'possible_bug'},
            {'row':2,'category':'possible_feature'},
            {'row':3,'category':'possible_documentation'}])

    def test_insufficient_evidence(self):
        for x in ('','🤔','More context','guide '*5,'inconnu','x'*513+' app freezes'):
            self.assertIsNone(suggest(x))

    def test_accent_and_case(self):
        self.assertEqual(suggest('LE MANUEL EST OBSOLÈTE'), 'possible_documentation')
        self.assertEqual(suggest('THE APP FREEZES'), 'possible_bug')

    def test_body_excluded(self):
        raw = json.dumps([dict(title='More context',body='The app freezes after login')]).encode()
        self.assertEqual(triage_batch(raw, ai=True)['ai_suggestions'], [])

    def test_report_privacy(self):
        marker = 'PRIVATE_ZYX928'
        raw = json.dumps([dict(title='The app freezes '+marker,body=marker)]).encode()
        result = triage_batch(raw, ai=True)
        self.assertTrue(result['ai_suggestions'])
        for output in (json.dumps(result),markdown_report(result)):
            self.assertNotIn(marker, output)

    def test_cli_single(self):
        result = subprocess.run([sys.executable,'-m','openmaintainer','triage','-','--ai','--format','json'],
                                cwd=ROOT,input=b'The application freezes',capture_output=True,check=True)
        report = json.loads(result.stdout)
        self.assertEqual(report['suggested_category'],'unclassified')
        self.assertEqual(report['ai_suggestion'],'possible_bug')

    def test_cli_batch_check(self):
        result = subprocess.run([sys.executable,'-m','openmaintainer','batch','-','--ai','--check'],
                                cwd=ROOT,input=SAMPLE,capture_output=True)
        self.assertEqual(result.returncode,1)
        self.assertIn(b'Row 1: possible_bug',result.stdout)

    def test_no_evaluation_title_in_training(self):
        training = set((ROOT/'ml/training.txt').read_text(encoding='utf8').splitlines())
        evaluation = (ROOT/'ml/evaluation.txt').read_text(encoding='utf8').splitlines()
        self.assertFalse(training.intersection(row.split('|')[1] for row in evaluation))
