import json
from pathlib import Path
import subprocess
import sys
import unittest

from openmaintainer.batch import MAX_BATCH_BYTES, MAX_ROWS, triage_batch
from openmaintainer.report import markdown_report, MAX_ISSUE_BYTES

ROOT = Path(__file__).resolve().parents[1]
QUEUE = ROOT / "examples" / "queue.json"


def review(rows):
    return triage_batch(json.dumps(rows).encode())


class BatchTests(unittest.TestCase):
    def test_multilingual_queue(self):
        result = triage_batch(QUEUE.read_bytes())
        self.assertEqual(result["categories"], {"possible_bug": 3, "possible_feature": 1,
                                                "possible_documentation": 1, "unclassified": 1})
        self.assertEqual(result["follow_up"], [{"row": 2, "missing": ["actual_behavior"]}])
        self.assertEqual(result["unclassified_rows"], [6])
        self.assertIn("Row 2: actual behavior", markdown_report(result))

    def test_empty_queue(self):
        self.assertEqual(review([])["total"], 0)

    def test_counts_not_deduplicated(self):
        r = review([{"title": "Bug", "body": None}] * MAX_ROWS)
        self.assertEqual(r["incomplete_bugs"], MAX_ROWS)
        self.assertEqual(r["missing_counts"]["environment"], MAX_ROWS)
        self.assertEqual(r["follow_up"][-1]["row"], MAX_ROWS)

    def test_row_limit(self):
        with self.assertRaises(ValueError):
            review([{"title": "Bug"}] * (MAX_ROWS + 1))

    def test_byte_limit(self):
        self.assertEqual(triage_batch(b"[]".ljust(MAX_BATCH_BYTES))["total"], 0)
        with self.assertRaises(ValueError):
            triage_batch(b"[]".ljust(MAX_BATCH_BYTES + 1))

    def test_per_issue_utf8_limit(self):
        body = "é" * ((MAX_ISSUE_BYTES - 4) // 2)
        self.assertEqual(review([{"title": "Bug", "body": body}])["total"], 1)
        with self.assertRaises(ValueError):
            review([{"title": "Bug", "body": body + "a"}])

    def test_invalid_rows(self):
        for row in [None, {}, {"title": " "}, {"title": "x\ny"}, {"title": "Bug", "body": 3},
                    {"title": "Bug", "pull_request": {}}, {"title": "\ud800"}]:
            with self.subTest(row=row), self.assertRaisesRegex(ValueError, "Row 2"):
                review([{"title": "ok"}, row])

    def test_invalid_json(self):
        for raw in [b"{}", b"[", b"\xff", b'[{"title":"a","title":"b"}]',
                    b'[{"title":"a","x":NaN}]', b"[" * 5000 + b"]" * 5000]:
            with self.subTest(size=len(raw)), self.assertRaises(ValueError):
                triage_batch(raw)

    def test_no_raw_metadata(self):
        marker = "PRIVATE_EXAMPLE_791"
        result = review([{"title": "Bug " + marker, "body": marker, "user": {"login": marker},
                          "number": 9876543, "url": marker}])
        for output in [json.dumps(result), markdown_report(result)]:
            self.assertNotIn(marker, output)
            self.assertNotIn("9876543", output)

    def cli(self, data, *args):
        return subprocess.run([sys.executable, "-m", "openmaintainer", "batch", *args],
                              cwd=ROOT, input=data, capture_output=True, timeout=10)

    def test_cli_check(self):
        result = self.cli(b"", str(QUEUE), "--format", "json", "--check")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["incomplete_bugs"], 1)
        self.assertEqual(self.cli(QUEUE.read_bytes(), "-").returncode, 0)
        self.assertEqual(self.cli(b'[{"title":"More context"}]', "-", "--check").returncode, 0)

    def test_no_partial_report(self):
        result = self.cli(b'[{"title":"Bug PRIVATE_EXAMPLE"},{"PRIVATE_EXAMPLE":1}]', "-")
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertIn(b"Row 2", result.stderr)
        self.assertNotIn(b"PRIVATE_EXAMPLE", result.stderr)

    def test_cli_byte_cap(self):
        self.assertEqual(self.cli(b"[]".ljust(MAX_BATCH_BYTES + 1), "-").returncode, 2)
