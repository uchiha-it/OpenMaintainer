"""Deterministic, read-only repository and issue reports."""
from __future__ import annotations

import os
import re
from collections import Counter
from pathlib import Path
from typing import Any

from .sections import classify

MAX_ENTRIES = 20_000
MAX_DEPTH = 30
MAX_ISSUE_BYTES = 65_536

IGNORED_DIRS = frozenset({
    ".git", ".venv", "venv", "node_modules", "__pycache__", "dist",
    "build", "vendor", ".pytest_cache", ".mypy_cache", "coverage",
})
SOURCE_SUFFIXES = {
    ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
    ".jsx": "JavaScript", ".tsx": "TypeScript", ".go": "Go", ".rs": "Rust",
    ".java": "Java", ".kt": "Kotlin", ".rb": "Ruby", ".php": "PHP",
    ".c": "C", ".h": "C/C++ header", ".cpp": "C++", ".cs": "C#",
    ".swift": "Swift", ".sh": "Shell",
}
MANIFESTS = frozenset({
    "pyproject.toml", "setup.py", "requirements.txt", "package.json",
    "cargo.toml", "go.mod", "pom.xml", "build.gradle", "gemfile",
    "composer.json", "makefile", "deno.json", "deno.jsonc",
})
DOC_MARKERS = {
    "readme": ("readme",),
    "license": ("license", "licence", "copying"),
    "contributing": ("contributing",),
    "security": ("security",),
    "changelog": ("changelog", "changes", "history"),
}


def _doc_matches(name: str, markers: tuple[str, ...]) -> bool:
    return any(name == marker or name.startswith(marker + ".") for marker in markers)


def reject_symlink_path(path: Path) -> None:
    """Check every component, including ancestors of an explicit input."""
    if any(part.is_symlink() for part in (path, *path.parents)):
        raise ValueError("Symbolic links are not allowed in input paths.")


def inspect_repository(root: Path, max_entries: int = MAX_ENTRIES) -> dict[str, Any]:
    """Inspect file names only; never read/execute repository files or follow symlinks."""
    if not 1 <= max_entries <= MAX_ENTRIES:
        raise ValueError(f"max_entries must be between 1 and {MAX_ENTRIES}")
    reject_symlink_path(root)
    if not root.is_dir():
        raise ValueError("Repository root must be an existing non-symlink directory.")
    root = root.absolute()
    stack: list[tuple[Path, int]] = [(root, 0)]
    examined = files = test_files = skipped_symlinks = skipped_dirs = unreadable = 0
    truncated = False
    languages: Counter[str] = Counter()
    docs = {key: False for key in DOC_MARKERS}
    manifests: set[str] = set()
    while stack and not truncated:
        directory, depth = stack.pop()
        try:
            with os.scandir(directory) as entries:
                for entry in entries:
                    if examined >= max_entries:
                        truncated = True
                        break
                    examined += 1
                    name = entry.name.lower()
                    try:
                        if entry.is_symlink():
                            skipped_symlinks += 1
                            continue
                        if entry.is_dir(follow_symlinks=False):
                            if name in IGNORED_DIRS or (name.startswith(".") and name != ".github"):
                                skipped_dirs += 1
                            elif depth >= MAX_DEPTH:
                                skipped_dirs += 1
                                truncated = True
                                break
                            else:
                                stack.append((Path(entry.path), depth + 1))
                            continue
                        if not entry.is_file(follow_symlinks=False):
                            continue
                        files += 1
                        if depth == 0:
                            for key, markers in DOC_MARKERS.items():
                                docs[key] |= _doc_matches(name, markers)
                            if name in MANIFESTS:
                                manifests.add(name)
                        parts = Path(entry.path).relative_to(root).parts
                        suffix = Path(name).suffix
                        if suffix in SOURCE_SUFFIXES:
                            languages[SOURCE_SUFFIXES[suffix]] += 1
                            test_dir = any(part.lower() in {"tests", "test", "__tests__", "spec"} for part in parts[:-1])
                            test_name = name.startswith("test_") or bool(re.search(r"(?:_test|_spec|\.test|\.spec)\.[^.]+$", name))
                            if test_dir or test_name:
                                test_files += 1
                    except OSError:
                        unreadable += 1
        except OSError:
            unreadable += 1
    recommendations = []
    prefix = "Verify whether the repository includes" if truncated or unreadable else "Consider adding"
    for key, present in docs.items():
        if not present:
            recommendations.append(f"{prefix} a root-level {key.upper()} document.")
    if not test_files:
        recommendations.append("Check or document the test suite; filename heuristics did not identify tests in the inspected entries.")
    if not manifests:
        recommendations.append("Document build or installation steps if the project needs them.")
    return {
        "report_type": "repository",
        "files": files,
        "entries_examined": examined,
        "test_files_detected": test_files,
        "languages_by_extension": dict(sorted(languages.items())),
        "root_documents": docs,
        "recognized_root_manifests": sorted(manifests),
        "skipped_symlinks": skipped_symlinks,
        "skipped_directories": skipped_dirs,
        "unreadable_entries": unreadable,
        "truncated": truncated,
        "recommendations": recommendations,
        "limitations": [
            "Filename and extension heuristics only; no contents, credentials or Git history read.",
            "Test detection does not measure coverage, quality or passing tests.",
            "Skipped directories may contain additional files; review findings manually.",
        ],
    }


def triage_issue(issue: str) -> dict[str, Any]:
    """Assess structure of a supplied issue. No model or repository execution."""
    if len(issue.encode("utf-8")) > MAX_ISSUE_BYTES:
        raise ValueError(f"Issue exceeds {MAX_ISSUE_BYTES} UTF-8 bytes.")
    if not issue.strip():
        raise ValueError("Issue text is empty.")
    kind, fields = classify(issue)
    missing = [field for field, present in fields.items() if not present] if kind == "possible_bug" else []
    steps = []
    if missing:
        steps.append("Ask the reporter to supply the missing sections listed in this report.")
    if kind == "possible_bug":
        steps.append("Have a maintainer confirm expected behavior and review the reproduction notes.")
    elif kind == "possible_feature":
        steps.append("Clarify the use case, scope and acceptance criteria with the reporter.")
    elif kind == "possible_documentation":
        steps.append("Confirm which documentation page needs improvement and the desired correction.")
    else:
        steps.append("Have a maintainer classify the issue and ask for relevant context.")
    steps.append("Validate the report manually before assigning labels or making changes.")
    return {
        "report_type": "issue",
        "suggested_category": kind,
        "recognized_bug_sections": fields,
        "missing_bug_sections": missing,
        "suggested_next_steps": steps,
        "limitations": [
            "Limited English and French headings and title keywords. Fenced code and quoted lines are ignored.",
            "A present section is not evidence of correctness or completeness.",
            "No cause, severity, vulnerability or fix is inferred; a human must review.",
        ],
    }


def markdown_report(report: dict[str, Any]) -> str:
    """Render reports using only tool-controlled labels and bounded metadata."""
    lines = ["# OpenMaintainer report", "", "**Advisory only — human review required.**", ""]
    if report["report_type"] == "batch":
        lines += ["## Issue queue", "", f"- Issues reviewed: {report['total']}",
                  f"- Incomplete possible bugs: {report['incomplete_bugs']}"]
        for key, label in (("categories", "Categories"), ("missing_counts", "Missing sections")):
            lines += ["", f"## {label}", ""]
            lines += [f"- {k.replace('_', ' ')}: {v}" for k, v in report[key].items()] or ["- None"]
        lines += ["", "## Ask for missing information", ""]
        for item in report["follow_up"]:
            fields = ", ".join(field.replace("_", " ") for field in item["missing"])
            lines.append(f"- Row {item['row']}: {fields}")
        if not report["follow_up"]:
            lines.append("- No incomplete bugs flagged.")
        pending = ", ".join(map(str, report["unclassified_rows"])) or "none"
        lines += ["", f"Rows needing manual classification: {pending}"]
    elif report["report_type"] == "repository":
        lines += ["## Repository inventory", ""]
        for key, label in (
            ("files", "Files observed"), ("entries_examined", "Entries examined"),
            ("test_files_detected", "Potential test files"), ("skipped_symlinks", "Symlinks skipped"),
            ("skipped_directories", "Directories skipped"), ("unreadable_entries", "Unreadable entries"),
        ):
            lines.append(f"- {label}: {report[key]}")
        lines.append(f"- Partial scan: {'yes' if report['truncated'] else 'no'}")
        lines += ["", "## Languages (by file extension)", ""]
        lines += [f"- {name}: {count}" for name, count in report["languages_by_extension"].items()] or ["- No recognized source extensions."]
        lines += ["", "## Root documents", ""]
        lines += [f"- {key}: {'observed' if found else 'not observed'}" for key, found in report["root_documents"].items()]
        lines += ["", "## Recognized root manifests", ""]
        lines += [f"- {name}" for name in report["recognized_root_manifests"]] or ["- None observed."]
        lines += ["", "## Suggested next steps", ""]
        lines += [f"- {item}" for item in report["recommendations"]] or ["- No suggestions from the current heuristics."]
    else:
        lines += ["## Issue triage", "", f"- Suggested category: {report['suggested_category']}", "", "## Missing bug report sections", ""]
        lines += [f"- {item.replace('_', ' ')}" for item in report["missing_bug_sections"]] or ["- None detected or not applicable."]
        lines += ["", "## Suggested next steps", ""]
        lines += [f"- {item}" for item in report["suggested_next_steps"]]
    if "ai_suggestions" in report:
        lines += ["", "## Local AI suggestions for review", ""]
        lines += [f"- Row {s['row']}: {s['category']}" for s in report["ai_suggestions"]] or ["- No suggestions."]
    if "ai_suggestion" in report:
        lines += ["", "## Local AI suggestion for review", "", report["ai_suggestion"] or "Insufficient evidence."]
    lines += ["", "## Limitations", ""] + [f"- {item}" for item in report["limitations"]]
    return "\n".join(lines) + "\n"
