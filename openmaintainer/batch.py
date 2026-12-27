"""Offline triage of one JSON array. Output uses one-based positions only."""
from collections import Counter
import json

from .report import triage_issue

MAX_BATCH_BYTES = 1024 * 1024
MAX_ROWS = 250


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Duplicate key")
    return obj


def _invalid_constant(_value):
    raise ValueError("Non-standard JSON number")


def triage_batch(raw: bytes, *, ai: bool = False) -> dict:
    if len(raw) > MAX_BATCH_BYTES:
        raise ValueError("Batch exceeds 1 MiB.")
    try:
        rows = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique,
                          parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        raise ValueError("Expected valid UTF-8 JSON with unique keys.") from None
    if not isinstance(rows, list) or len(rows) > MAX_ROWS:
        raise ValueError(f"Expected a JSON array of up to {MAX_ROWS} issues.")

    suggestions = []
    categories = Counter()
    missing = Counter()
    follow_up = []
    unclassified = []
    for position, row in enumerate(rows, 1):
        if not isinstance(row, dict) or "pull_request" in row:
            raise ValueError(f"Row {position}: expected an issue object.")
        title, body = row.get("title"), row.get("body")
        if body is None:
            body = ""
        if (not isinstance(title, str) or not title.strip()
                or len(title.splitlines()) != 1 or not isinstance(body, str)):
            raise ValueError(f"Row {position}: expected a single-line title and optional text body.")
        try:
            report = triage_issue(title.strip() + "\n" + body)
        except ValueError:
            raise ValueError(f"Row {position}: invalid Unicode or issue over 64 KiB.") from None
        kind = report["suggested_category"]
        categories[kind] += 1
        if kind == "unclassified":
            unclassified.append(position)
            if ai:
                from .local_ai import suggest
                category = suggest(title)
                if category:
                    suggestions.append({"row": position, "category": category})
        fields = report["missing_bug_sections"]
        if fields:
            missing.update(fields)
            follow_up.append({"row": position, "missing": fields})

    return {
        "report_type": "batch",
        **({"ai_suggestions": suggestions} if ai else {}),
        "total": len(rows),
        "categories": dict(sorted(categories.items())),
        "missing_counts": dict(sorted(missing.items())),
        "incomplete_bugs": len(follow_up),
        "follow_up": follow_up,
        "unclassified_rows": unclassified,
        "limitations": [
            "Row numbers start at 1 and refer only to the original input order.",
            "Review unclassified rows manually. Section presence does not verify correctness.",
        ],
    }
