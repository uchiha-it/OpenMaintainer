import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr
from pathlib import Path

from openmaintainer.cli import main
from openmaintainer.inventory_diff import read_inventory
from openmaintainer.report import inspect_repository


class InventoryDiffTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.directory = Path(tmp.name)
        root = self.directory / "workspace"
        root.mkdir()
        (root / "LICENSE").touch()
        (root / "test_sample.py").touch()
        self.before = inspect_repository(root)
        self.after = inspect_repository(root)

    def run_diff(self, code=0, check=True):
        paths = []
        for name, data in (("before", self.before), ("after", self.after)):
            p = self.directory / name
            p.write_text(json.dumps(data))
            paths.append(str(p))
        stdout, stderr = io.StringIO(), io.StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            status = main(["inventory-diff", *paths] + (["--check"] if check else []))
        self.assertEqual(status, code)
        self.assertNotIn("private-sample", stdout.getvalue() + stderr.getvalue())
        return json.loads(stdout.getvalue()) if status != 2 else None

    def test_identical(self):
        self.assertEqual(self.run_diff()["status"], "ok")

    def test_document_change(self):
        self.after["root_documents"].update(license=False, readme=True)
        result = self.run_diff(1)
        self.assertEqual(result["no_longer_observed"], ["license"])
        self.assertEqual(result["newly_observed"], ["readme"])

    def test_decreased_test_count(self):
        self.after["test_files_detected"] = 0
        self.assertEqual(self.run_diff(1)["test_file_delta"], -1)
        self.assertEqual(self.run_diff(check=False)["status"], "review")

    def test_partial_suppresses_deltas(self):
        self.before["truncated"] = True
        self.after["unreadable_entries"] = 1
        result = self.run_diff(3)
        self.assertEqual(result["incomplete"], ["before", "after"])
        self.assertIsNone(result["test_file_delta"])
        self.assertIsNone(result["no_longer_observed"])

    def test_rejects_boolean_count(self):
        self.after["files"] = True
        self.run_diff(2)

    def test_rejects_invalid_counts(self):
        self.after["test_files_detected"] = 3
        self.run_diff(2)

    def test_document_keys_are_allowlisted(self):
        self.after["root_documents"]["private-sample"] = True
        self.run_diff(2)

    def test_ignores_extraneous_text(self):
        self.before["recommendations"] = ["private-sample"]
        self.run_diff()

    def test_duplicate_keys(self):
        with self.assertRaisesRegex(ValueError, "unique keys"):
            read_inventory(b'{"a":1,"a":2}')
