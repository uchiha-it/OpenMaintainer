"""Small offline Markdown recognizer. Never returns issue text to the renderer."""
import re
import unicodedata

ALIASES = {
    "environment": (
        "environment", "version", "system info", "configuration", "versions",
        "environnement", "système",
    ),
    "reproduction_steps": (
        "reproduction", "steps to reproduce", "reproduction steps", "repro", "steps",
        "étapes de reproduction", "étapes pour reproduire", "comment reproduire",
    ),
    "expected_behavior": (
        "expected behavior", "expected behaviour", "expected result", "expected",
        "comportement attendu", "résultat attendu",
    ),
    "actual_behavior": (
        "actual behavior", "actual behaviour", "actual result", "observed behavior", "actual",
        "comportement observé", "résultat obtenu", "résultat observé", "comportement réel",
    ),
}


def normalize(text):
    decomposed = unicodedata.normalize("NFD", text.casefold())
    plain = "".join(c for c in decomposed if unicodedata.category(c) != "Mn")
    return " ".join(plain.strip(" \t*_:：#?!.").split())


HEADINGS = {normalize(alias): key for key, aliases in ALIASES.items() for alias in aliases}
EMPTY = {normalize(item) for item in (
    "", "n/a", "na", "none", "todo", "tbd", "unknown", "not provided", "...",
    "-", "_No response_", "à compléter", "inconnu", "aucune réponse", "sans réponse",
    "…", "[]", "[ ]",
)}
TITLE_PATTERNS = [
    ("possible_bug", re.compile(r"\b(?:bug|crash|regression|traceback|exception|fails?|broken|erreur|panne)\b")),
    ("possible_feature", re.compile(r"\b(?:feature|enhancement|request|proposal|fonctionnalite|amelioration)\b")),
    ("possible_documentation", re.compile(r"\b(?:docs?|documentation|typo|readme)\b")),
]
HEADING = re.compile(r"^[ \t]{0,3}#{1,6}[ \t]+(.+)$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
LIST_MARK = re.compile(r"^(?:[-*+]\s+|\d+[.)]\s+)")


def visible_lines(text):
    """Skip HTML comments, quoted lines and fenced examples in a single pass."""
    comment = False
    fence = ""
    for line in text.splitlines():
        if fence:
            marker = line.strip()
            if len(marker) >= len(fence) and not marker.strip(fence[0]):
                fence = ""
            continue
        if not comment:
            if line.lstrip().startswith(">"):
                continue
            match = FENCE.match(line)
            if match:
                fence = match[1]
                continue
        parts = []
        start = 0
        while start < len(line):
            token = "-->" if comment else "<!--"
            end = line.find(token, start)
            if end == -1:
                if not comment:
                    parts.append(line[start:])
                break
            if not comment:
                parts.append(line[start:end])
            start = end + len(token)
            comment = not comment
        visible = "".join(parts).rstrip()
        if visible and not visible.lstrip().startswith(">"):
            yield visible


def classify(text):
    fields = dict.fromkeys(ALIASES, False)
    current = None
    title = ""
    bug_template = False
    for line in visible_lines(text):
        if not title:
            title = normalize(line)
        heading = HEADING.match(line)
        if heading:
            current = HEADINGS.get(normalize(heading[1]))
            if current and current != "environment":
                bug_template = True
        elif current and normalize(LIST_MARK.sub("", line.strip())) not in EMPTY:
            fields[current] = True
    kind = next((name for name, pattern in TITLE_PATTERNS if pattern.search(title)), "unclassified")
    if bug_template or (kind == "unclassified" and fields["environment"]):
        kind = "possible_bug"
    return kind, fields
