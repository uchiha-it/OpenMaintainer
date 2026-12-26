"""Deterministic, read-only repository and issue reports."""
from __future__ import annotations

import os
import re
from collections import Counter
from pathlib import Path
from typing import Any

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
    "composer.json", "makefile",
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


def inspect_repository(root: Path, max_entries: int = MAX_ENTRIES) -> dict[str, Any]:
    """Inspect file names only; never read/execute repository files or follow symlinks."""
    if not 1 <= max_entries <= MAX_ENTRIES:
        raise ValueError(f"max_entries must be between 1 and {MAX_ENTRIES}")
    if root.is_symlink() or not root.is_dir():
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


FIELD_ALIASES = {
    "environment": ("environment", "version", "system info", "configuration", "versions"),
    "reproduction_steps": ("reproduction", "steps to reproduce", "reproduction steps", "repro", "steps"),
    "expected_behavior": ("expected behavior", "expected result", "expected"),
    "actual_behavior": ("actual behavior", "actual result", "observed behavior", "actual"),
}
PLACEHOLDERS = {"n/a", "na", "none", "todo", "tbd", "unknown", "not provided", "...", "-", "_no response_"}


def _section_has_content(value: str) -> bool:
    value = re.sub(r"<!--.*?-->", "", value, flags=re.DOTALL).strip()
    value = re.sub(r"^(?:[-*]\s+|\d+\.\s+)", "", value, flags=re.MULTILINE).strip()
    return bool(value) and value.lower() not in PLACEHOLDERS


def triage_issue(issue: str) -> dict[str, Any]:
    """Assess structure of a supplied issue. No model or repository execution."""
    if len(issue.encode("utf-8")) > MAX_ISSUE_BYTES:
        raise ValueError(f"Issue exceeds {MAX_ISSUE_BYTES} UTF-8 bytes.")
    if not issue.strip():
        raise ValueError("Issue text is empty.")
    fields = dict.fromkeys(FIELD_ALIASES, False)
    cleaned = re.sub(r"<!--.*?-->", "", issue, flags=re.DOTALL)
    pieces = re.split(r"(?m)^[ \t]{0,3}#{1,6}[ \t]+([^\r\n]+)\r?\n", cleaned)
    for index in range(1, len(pieces), 2):
        heading = re.sub(r"[^a-z0-9 ]", "", pieces[index].lower()).strip()
        content = pieces[index + 1]
        for field, aliases in FIELD_ALIASES.items():
            if heading in aliases and _section_has_content(content):
                fields[field] = True
    # Headings alone are signals for a bug template, not proof of a malfunction.
    lower = cleaned.lower()
    first_line = next((line.strip().lower() for line in cleaned.splitlines() if line.strip()), "")
    if re.search(r"\b(?:bug|crash|regression|traceback|exception|fails?|broken)\b", first_line) or any(fields.values()):
        kind = "possible_bug"
    elif re.search(r"\b(?:feature|enhancement|request|proposal)\b", first_line):
        kind = "possible_feature"
    elif re.search(r"\b(?:docs?|documentation|typo|readme)\b", first_line):
        kind = "possible_documentation"
    elif re.search(r"\b(?:steps to reproduce|actual behavior|expected behavior)\b", lower):
        kind = "possible_bug"
    else:
        kind = "unclassified"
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
            "English heading and introductory keyword heuristics only.",
            "A present section is not evidence of correctness or completeness.",
            "No cause, severity, vulnerability or fix is inferred; a human must review.",
        ],
    }


def markdown_report(report: dict[str, Any]) -> str:
    """Render reports using only tool-controlled labels and bounded metadata."""
    lines = ["# OpenMaintainer report", "", "**Advisory only — human review required.**", ""]
    if report["report_type"] == "repository":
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
    lines += ["", "## Limitations", ""] + [f"- {item}" for item in report["limitations"]]
    return "\n".join(lines) + "\n"
