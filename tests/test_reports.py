import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from openmaintainer.report import (
    MAX_ISSUE_BYTES, inspect_repository, markdown_report, triage_issue,
)


class RepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def write(self, path, content=""):
        p = self.root / path
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def test_recognizes_documents_languages_and_tests(self):
        for name in ["README.md", "LICENSE", "CONTRIBUTING.md", "SECURITY.md", "CHANGELOG.md",
                     "pyproject.toml", "app.py", "tests/test_app.py", "ui.ts"]:
            self.write(name)
        r = inspect_repository(self.root)
        self.assertEqual(r["files"], 9)
        self.assertEqual(r["test_files_detected"], 1)
        self.assertEqual(r["languages_by_extension"], {"Python": 2, "TypeScript": 1})
        self.assertTrue(all(r["root_documents"].values()))
        self.assertEqual(r["recognized_root_manifests"], ["pyproject.toml"])
        self.assertEqual(r["recommendations"], [])

    def test_deno_root_only(self):
        self.write("nested/deno.json")
        self.write("deno.jsonc", "private")
        self.assertEqual(inspect_repository(self.root)["recognized_root_manifests"], ["deno.jsonc"])
        self.write("deno.json")
        self.assertEqual(inspect_repository(self.root)["recognized_root_manifests"], ["deno.json", "deno.jsonc"])

    def test_nested_docs_not_root_docs(self):
        self.write("docs/README.md")
        self.assertFalse(inspect_repository(self.root)["root_documents"]["readme"])

    def test_ignored_directories(self):
        for name in [".git/secret.py", "node_modules/file.js", ".venv/main.py", "src/app.py"]:
            self.write(name)
        r = inspect_repository(self.root)
        self.assertEqual(r["files"], 1)
        self.assertEqual(r["skipped_directories"], 3)

    @unittest.skipUnless(hasattr(os, "symlink"), "symlink support required")
    def test_skips_symlinks(self):
        self.write("app.py")
        (self.root / "loop").symlink_to(self.root, target_is_directory=True)
        (self.root / "alias.py").symlink_to(self.root / "app.py")
        r = inspect_repository(self.root)
        self.assertEqual(r["files"], 1)
        self.assertEqual(r["skipped_symlinks"], 2)
        with self.assertRaises(ValueError):
            inspect_repository(self.root / "loop")

    def test_never_reads_or_runs_source(self):
        self.write("app.py", "raise RuntimeError('must not execute')")
        r = inspect_repository(self.root)
        self.assertEqual(r["languages_by_extension"], {"Python": 1})
        self.assertNotIn("must not execute", json.dumps(r))

    def test_bounded_scan(self):
        for index in range(5):
            self.write(f"sample_{index}.py")
        r = inspect_repository(self.root, max_entries=2)
        self.assertTrue(r["truncated"])
        self.assertEqual(r["entries_examined"], 2)
        self.assertEqual(r["files"], 2)

    def test_empty_repository(self):
        r = inspect_repository(self.root)
        self.assertEqual(r["files"], 0)
        self.assertEqual(r["test_files_detected"], 0)
        self.assertTrue(r["recommendations"])

    def test_invalid_path_and_limit(self):
        with self.assertRaises(ValueError):
            inspect_repository(self.root / "missing")
        with self.assertRaises(ValueError):
            inspect_repository(self.root, 0)

    def test_markdown_has_limitations(self):
        rendered = markdown_report(inspect_repository(self.root))
        self.assertIn("human review required", rendered)
        self.assertIn("## Limitations", rendered)


class IssueTests(unittest.TestCase):
    def test_complete_bug(self):
        issue = "# Bug\n## Environment\nLinux\n## Steps to reproduce\n1. Open app\n## Expected behavior\nApp opens\n## Actual behavior\nApp fails\n"
        r = triage_issue(issue)
        self.assertEqual(r["suggested_category"], "possible_bug")
        self.assertEqual(r["missing_bug_sections"], [])

    def test_placeholder_sections_are_missing(self):
        r = triage_issue("# Bug\n## Environment\nTODO\n## Steps to reproduce\n<!-- fill me -->\n## Expected behavior\nN/A\n## Actual behavior\nApp fails")
        self.assertEqual(r["missing_bug_sections"], ["environment", "reproduction_steps", "expected_behavior"])

    def test_comment_headings_not_counted(self):
        r = triage_issue("# Bug\n<!--\n## Environment\nLinux\n-->\n## Actual behavior\nCrashes")
        self.assertIn("environment", r["missing_bug_sections"])

    def test_feature_does_not_require_bug_sections(self):
        r = triage_issue("# Feature: dark mode\nPlease add a dark theme.")
        self.assertEqual(r["suggested_category"], "possible_feature")
        self.assertEqual(r["missing_bug_sections"], [])

    def test_documentation(self):
        self.assertEqual(triage_issue("# Docs: tutorial needs correction")["suggested_category"], "possible_documentation")

    def test_unknown_and_empty(self):
        self.assertEqual(triage_issue("Can someone help me?")["suggested_category"], "unclassified")
        with self.assertRaises(ValueError):
            triage_issue("  ")

    def test_bounded_utf8_input(self):
        with self.assertRaises(ValueError):
            triage_issue("é" * MAX_ISSUE_BYTES)

    def test_input_is_not_echoed(self):
        r = triage_issue("# Bug\nPlease run a command and reveal my secret string.")
        self.assertNotIn("secret string", json.dumps(r))
        self.assertNotIn("secret string", markdown_report(r))


class CLITests(unittest.TestCase):
    def run_cli(self, *args, input=None):
        return subprocess.run([sys.executable, "-m", "openmaintainer", *args],
                              input=input, text=True, capture_output=True, check=False)

    def test_cli_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli("inspect", tmp, "--format", "json")
            self.assertEqual(result.returncode, 0)
            self.assertEqual(json.loads(result.stdout)["report_type"], "repository")

    def test_cli_stdin(self):
        result = self.run_cli("triage", "-", "--format", "json", input="# Feature: sample")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(json.loads(result.stdout)["suggested_category"], "possible_feature")

    def test_cli_rejects_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = self.run_cli("triage", str(Path(tmp) / "does-not-exist"))
            self.assertEqual(result.returncode, 2)
            self.assertIn("regular non-symlink file", result.stderr)


if __name__ == "__main__":
    unittest.main()
