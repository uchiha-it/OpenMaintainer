"""Command-line interface; reports go to stdout and never modify repositories."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .review import snapshot, parse, compare, load_snapshot
from .batch import MAX_BATCH_BYTES, triage_batch
from .report import MAX_ISSUE_BYTES, inspect_repository, markdown_report, reject_symlink_path, triage_issue


class PrivateParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "openmaintainer: invalid arguments. See --help.\n")


def main(argv: list[str] | None = None) -> int:
    parser = PrivateParser(prog="openmaintainer", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    inspect = commands.add_parser("inspect", help="Inventory an explicitly selected local directory (names only)")
    inspect.add_argument("path", type=Path)
    inspect.add_argument("--max-entries", type=int, default=20_000)
    triage = commands.add_parser("triage", help="Review the structure of an explicitly provided Markdown issue")
    triage.add_argument("issue", help="UTF-8 file path or - for stdin")
    triage.add_argument("--check", action="store_true",
                        help="Exit 1 for a possible bug with missing sections")
    batch = commands.add_parser("batch", help="Review a local JSON array of issues")
    batch.add_argument("issue", help="UTF-8 JSON file or - for stdin")
    batch.add_argument("--check", action="store_true", help="Exit 1 for incomplete possible bugs")
    for command in (triage, batch):
        command.add_argument("--ai", action="store_true", help="Suggest categories locally for unclassified titles")
    for command in (inspect, triage, batch):
        command.add_argument("--format", choices=("markdown", "json"), default="markdown")
    diff = commands.add_parser("inventory-diff", help="Compare inspect JSON reports from the same project")
    diff.add_argument("before")
    diff.add_argument("after")
    diff.add_argument("--check", action="store_true", help="Exit 1 for review, 3 for incomplete evidence")
    capture = commands.add_parser("snapshot", help="Prepare a private snapshot from a GitHub CLI JSON export")
    capture.add_argument("input",help="Local file or - for stdin")
    capture.add_argument("--project",required=True,help="Stable local alias")
    capture.add_argument("--at",required=True,help="Capture time YYYY-MM-DDTHH:MM:SSZ")
    review = commands.add_parser("compare",help="Compare snapshots and print a redacted JSON report")
    review.add_argument("before")
    review.add_argument("after")
    review.add_argument("--days",type=int,default=14)
    studio = commands.add_parser("studio", help="Create a local project report for the offline dashboard")
    studio.add_argument("project",type=Path)
    github = commands.add_parser("github", help="Read a public GitHub project without credentials")
    github.add_argument("repository",help="owner/repository")
    github.add_argument("--allow-network",action="store_true",required=True,help="Allow anonymous GitHub GET requests")
    github.add_argument("--subjects",action="store_true",help="Include up to 50 commit titles in the private report")
    for cmd in (studio,github):
        cmd.add_argument("--source",action="store_true",help="Read selected Python source without execution")
        cmd.add_argument("--symbols",action="store_true",help="Include Python symbol and module names")
        cmd.add_argument("--examples",action="store_true",help="Include supported literal doctest inputs and outputs")
    dashboard=commands.add_parser("dashboard",help="Write a new offline dashboard HTML file")
    dashboard.add_argument("output",type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == "dashboard":
            from importlib.resources import files
            if args.output.suffix.lower()!=".html":
                raise ValueError("Choose a new .html file.")
            reject_symlink_path(args.output)
            payload=files("openmaintainer").joinpath("OpenMaintainer.html").read_bytes()
            if args.output.exists():
                raise ValueError("Output already exists. Choose another name.")
            with args.output.open("xb") as stream:
                stream.write(payload)
            return 0
        if args.command in ("studio","github"):
            access = dict(source=args.source,symbols=args.symbols,examples=args.examples)
            if args.command=="studio":
                from .studio import inspect_local
                output = inspect_local(args.project,**access)
            else:
                from .public_repo import public_project
                output = public_project(args.repository,subjects=args.subjects,**access)
            print(json.dumps(output,ensure_ascii=True,separators=(",",":")))
            return 0
        if args.command in ("snapshot","compare","inventory-diff"):
            def read(path):
                if path == "-":
                    return sys.stdin.buffer.read(MAX_BATCH_BYTES+1)
                source = Path(path)
                reject_symlink_path(source)
                if not source.is_file():
                    raise ValueError("Expected a regular file.")
                with source.open("rb") as stream:
                    return stream.read(MAX_BATCH_BYTES+1)
            if args.command == "inventory-diff":
                from .inventory_diff import compare_inventory, read_inventory
                if args.before == args.after == "-":
                    raise ValueError("Only one report may use stdin.")
                result = compare_inventory(read_inventory(read(args.before)), read_inventory(read(args.after)))
                print(json.dumps(result, indent=2))
                return {"ok": 0, "review": 1, "inconclusive": 3}[result["status"]] if args.check else 0
            if args.command=="snapshot":
                out = snapshot(parse(read(args.input)),args.project,args.at)
            else:
                out = compare(load_snapshot(read(args.before)),load_snapshot(read(args.after)),args.days)
            print(json.dumps(out,ensure_ascii=False,separators=(",",":")))
            return 0
        if args.command == "inspect":
            report = inspect_repository(args.path, args.max_entries)
        else:
            limit = MAX_BATCH_BYTES if args.command == "batch" else MAX_ISSUE_BYTES
            if args.issue == "-":
                raw = sys.stdin.buffer.read(limit + 1)
            else:
                issue_path = Path(args.issue)
                reject_symlink_path(issue_path)
                if not issue_path.is_file():
                    raise ValueError("Issue must be a regular non-symlink file.")
                with issue_path.open("rb") as handle:
                    raw = handle.read(limit + 1)
            if args.command == "batch":
                report = triage_batch(raw, ai=args.ai)
            elif len(raw) > MAX_ISSUE_BYTES:
                raise ValueError(f"Issue exceeds {MAX_ISSUE_BYTES} bytes.")
            else:
                issue = raw.decode("utf-8")
                report = triage_issue(issue)
                if args.ai and report["suggested_category"] == "unclassified":
                    from .local_ai import suggest
                    report["ai_suggestion"] = suggest(issue.strip().splitlines()[0])
        if args.format == "json":
            print(json.dumps(report, indent=2, ensure_ascii=False))
        else:
            print(markdown_report(report), end="")
        if getattr(args, "check", False) and (report.get("missing_bug_sections") or report.get("incomplete_bugs")):
            return 1
    except UnicodeError:
        print("openmaintainer: invalid text encoding. Use UTF-8.", file=sys.stderr)
        return 2
    except OSError:
        print("openmaintainer: unable to read input or write output.", file=sys.stderr)
        return 2
    except ValueError as error:
        print(f"openmaintainer: {error}", file=sys.stderr)
        return 2
    return 0
