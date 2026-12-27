"""Compare two inspect reports without echoing filenames or user-provided text."""
from .report import DOC_MARKERS, MAX_ENTRIES
from .review import parse


def read_inventory(raw):
    data = parse(raw)
    if not isinstance(data, dict) or data.get("report_type") != "repository":
        raise ValueError("Expected an inspect JSON report.")
    for field in ("files", "test_files_detected", "unreadable_entries"):
        if type(data.get(field)) is not int or not 0 <= data[field] <= MAX_ENTRIES:
            raise ValueError("Invalid inventory count.")
    if data["test_files_detected"] > data["files"] or type(data.get("truncated")) is not bool:
        raise ValueError("Inconsistent inventory report.")
    docs = data.get("root_documents")
    if not isinstance(docs, dict) or docs.keys() != DOC_MARKERS.keys() or any(
            type(v) is not bool for v in docs.values()):
        raise ValueError("Expected the five root document flags.")
    return data


def compare_inventory(before, after):
    partial = [label for label, data in (("before", before), ("after", after))
               if data["truncated"] or data["unreadable_entries"]]
    result = {"report_type": "inventory_diff", "incomplete": partial,
              "status": "inconclusive", "no_longer_observed": None,
              "newly_observed": None, "file_delta": None, "test_file_delta": None}
    if partial:
        return result
    previous, current = before["root_documents"], after["root_documents"]
    missing = [k for k in DOC_MARKERS if previous[k] and not current[k]]
    gained = [k for k in DOC_MARKERS if current[k] and not previous[k]]
    tests = after["test_files_detected"] - before["test_files_detected"]
    result.update(status="review" if missing or tests < 0 else "ok",
                  no_longer_observed=missing, newly_observed=gained,
                  file_delta=after["files"] - before["files"], test_file_delta=tests)
    return result
