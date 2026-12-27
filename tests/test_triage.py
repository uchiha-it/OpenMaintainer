"""Synthetic regression cases. No real issues or user data are needed."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stderr
from io import StringIO

from openmaintainer.cli import main
from openmaintainer.report import inspect_repository, markdown_report, triage_issue

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
MARKER = "SYNTHETIC_PRIVATE_VALUE"


class TriageTests(unittest.TestCase):
    def test_examples(self):
        for filename, expected in [("bug-report.md", []),
                                   ("bug-fr.md", ["actual_behavior"])]:
            with self.subTest(filename=filename):
                report = triage_issue((EXAMPLES / filename).read_text(encoding="utf-8"))
                self.assertEqual(report["suggested_category"], "possible_bug")
                self.assertEqual(report["missing_bug_sections"], expected)

    def test_titles(self):
        for word, category in [("Crash", "bug"), ("Panne", "bug"), ("Erreur", "bug"),
                               ("Feature", "feature"), ("Amélioration", "feature"),
                               ("Docs", "documentation"), ("Documentation", "documentation")]:
            with self.subTest(word=word):
                self.assertEqual(triage_issue("# " + word)["suggested_category"], "possible_" + category)

    def test_empty_template(self):
        report = triage_issue("## Étapes de reproduction\n- TODO\n- N/A\n## Résultat obtenu")
        self.assertEqual(len(report["missing_bug_sections"]), 4)

    def test_mixed_languages_and_diacritics(self):
        r = triage_issue("# Bug\r\n### **Environnement**:\r\nLinux\r\n## Etapes de reproduction\r\n1. Test")
        self.assertEqual(r["missing_bug_sections"], ["expected_behavior", "actual_behavior"])

    def test_repeated_heading_preserves_answer(self):
        r = triage_issue("# Bug\n## Actual\nFreezes\n## Actual\nTODO")
        self.assertTrue(r["recognized_bug_sections"]["actual_behavior"])

    def test_fences(self):
        for marker in ("```", "~~~~"):
            with self.subTest(marker=marker):
                text = f"# Bug\n{marker}md\n## Actual\nWrong\n{marker}\n## Expected\nRight"
                found = triage_issue(text)["recognized_bug_sections"]
                self.assertFalse(found["actual_behavior"])
                self.assertTrue(found["expected_behavior"])

    def test_shorter_fence_does_not_close(self):
        r = triage_issue("# Bug\n````\n```\n## Actual\nWrong")
        self.assertFalse(any(r["recognized_bug_sections"].values()))

    def test_quotes_and_comments(self):
        r = triage_issue("# Bug\n## Expected\n> sample\n<!--\n## Steps\nwrong\n-->\n## Actual\ninconnu")
        self.assertFalse(any(r["recognized_bug_sections"].values()))

    def test_feature_with_environment(self):
        r = triage_issue("# Feature: export\n## Environment\nLinux")
        self.assertEqual(r["suggested_category"], "possible_feature")

    def test_comment_only(self):
        self.assertEqual(triage_issue("<!-- Bug -->")["suggested_category"], "unclassified")


class CliPrivacyTests(unittest.TestCase):
    def cli(self, *args, data=b""):
        return subprocess.run([sys.executable, "-m", "openmaintainer", *args],
                              input=data, capture_output=True, cwd=ROOT, timeout=10)

    def test_check_exit_status_and_json(self):
        for text, status in [("# Bug", 1), ("# Proposal", 0), ("", 2)]:
            result = self.cli("triage", "-", "--check", "--format", "json", data=text.encode())
            self.assertEqual(result.returncode, status)
            if status != 2:
                self.assertEqual(json.loads(result.stdout)["report_type"], "issue")

    def test_default_advisory(self):
        self.assertEqual(self.cli("triage", "-", data=b"# Bug").returncode, 0)

    def test_invalid_bytes(self):
        result = self.cli("triage", "-", data=MARKER.encode() + b"\xff")
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(MARKER.encode(), result.stdout + result.stderr)

    def test_invalid_arguments(self):
        result = self.cli("triage", "-", "--format", MARKER)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn(MARKER.encode(), result.stderr)

    def test_read_failure(self):
        stream = StringIO()
        with patch.object(Path, "open", side_effect=PermissionError(MARKER)), redirect_stderr(stream):
            self.assertEqual(main(["triage", str(EXAMPLES / "bug-fr.md")]), 2)
        self.assertNotIn(MARKER, stream.getvalue())

    def test_parent_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            alias = root / "alias"
            try:
                alias.symlink_to(EXAMPLES, target_is_directory=True)
            except (NotImplementedError, OSError):
                self.skipTest("Cannot create symlinks on this host")
            with self.assertRaises(ValueError):
                inspect_repository(alias / "..")
            self.assertEqual(self.cli("triage", str(alias / "bug-fr.md")).returncode, 2)

    def test_report_omits_names_and_text(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / (MARKER + ".py")).write_text(MARKER)
            for report in [inspect_repository(root), triage_issue("# Bug\n## Actual\n" + MARKER)]:
                for rendered in [json.dumps(report), markdown_report(report)]:
                    self.assertNotIn(MARKER, rendered)
                    self.assertNotIn(str(root), rendered)
