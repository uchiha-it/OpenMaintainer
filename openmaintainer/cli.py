"""Command-line interface; reports go to stdout and never modify repositories."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .report import MAX_ISSUE_BYTES, inspect_repository, markdown_report, triage_issue


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="openmaintainer", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Inventory an explicitly selected local directory (names only)")
    inspect.add_argument("path", type=Path)
    inspect.add_argument("--max-entries", type=int, default=20_000)
    triage = commands.add_parser("triage", help="Review the structure of an explicitly provided Markdown issue")
    triage.add_argument("issue", help="UTF-8 file path or - for stdin")
    for command in (inspect, triage):
        command.add_argument("--format", choices=("markdown", "json"), default="markdown")
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            report = inspect_repository(args.path, args.max_entries)
        else:
            if args.issue == "-":
                raw = sys.stdin.buffer.read(MAX_ISSUE_BYTES + 1)
            else:
                issue_path = Path(args.issue)
                if issue_path.is_symlink() or not issue_path.is_file():
                    raise ValueError("Issue must be a regular non-symlink file.")
                with issue_path.open("rb") as handle:
                    raw = handle.read(MAX_ISSUE_BYTES + 1)
            if len(raw) > MAX_ISSUE_BYTES:
                raise ValueError(f"Issue exceeds {MAX_ISSUE_BYTES} bytes.")
            report = triage_issue(raw.decode("utf-8"))
        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(markdown_report(report), end="")
    except (OSError, ValueError, UnicodeError) as error:
        print(f"openmaintainer: {error}", file=sys.stderr)
        return 2
    return 0
