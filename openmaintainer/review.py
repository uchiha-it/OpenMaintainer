"""Bounded offline comparison of two issue exports from one project."""
import json
from datetime import datetime
from .batch import MAX_BATCH_BYTES, MAX_ROWS, _invalid_constant, _unique
from .report import MAX_ISSUE_BYTES

DAY = 86400


def stamp(value):
    try:
        d = datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ")
        if d.year >= 1970 and len(value) == 20:
            return d
    except (TypeError, ValueError):
        pass
    raise ValueError("Use a valid UTC timestamp with whole seconds.")


def parse(raw):
    if len(raw) > MAX_BATCH_BYTES:
        raise ValueError("Input exceeds 1 MiB.")
    try:
        return json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique,
                          parse_constant=_invalid_constant)
    except (ValueError, RecursionError):
        raise ValueError("Expected UTF-8 JSON with unique keys.") from None


def snapshot(rows, project, captured):
    time = stamp(captured)
    if not isinstance(project, str) or not project.strip() or len(project)>120:
        raise ValueError("Use a project alias of 1 to 120 characters.")
    if not isinstance(rows,list) or len(rows)>MAX_ROWS:
        raise ValueError("Expected at most 250 issues.")
    seen = set()
    issues = []
    for row in rows:
        if not isinstance(row,dict) or "pull_request" in row:
            raise ValueError("Supply issues only.")
        number = row.get("number")
        title = row.get("title")
        body = row.get("body")
        if body is None:
            body = ""
        if (type(number) is not int or not 0<number<=2**53-1 or number in seen
                or row.get("state") not in ("OPEN","CLOSED")
                or not isinstance(title,str) or not title.strip() or len(title.splitlines())!=1
                or not isinstance(body,str) or len((title+"\n"+body).encode())>MAX_ISSUE_BYTES):
            raise ValueError("Check issue numbers, states, titles and sizes.")
        seen.add(number)
        if not stamp(row.get("createdAt"))<=stamp(row.get("updatedAt"))<=time:
            raise ValueError("Issue dates conflict with capture time.")
        issues.append(dict(number=number, state=row["state"], title=title, body=body,
                           createdAt=row["createdAt"], updatedAt=row["updatedAt"]))
    result = dict(project=project.strip(),capturedAt=captured,issues=issues)
    if len(json.dumps(result,ensure_ascii=False,separators=(',',':')).encode())>=MAX_BATCH_BYTES:
        raise ValueError("Snapshot exceeds size limit.")
    return result


def load_snapshot(raw):
    obj = parse(raw)
    if not isinstance(obj,dict):
        raise ValueError("Expected a snapshot object.")
    return snapshot(obj.get('issues'),obj.get('project'),obj.get('capturedAt'))


def compare(before, after, days=14):
    if type(days) is not int or not 1<=days<=365:
        raise ValueError("Choose 1 to 365 days.")
    start, end = stamp(before['capturedAt']), stamp(after['capturedAt'])
    if before['project']!=after['project'] or start>=end:
        raise ValueError("Use one project in chronological order.")
    old = {r['number']:r for r in before['issues']}
    current = {r['number']:r for r in after['issues']}
    rows = []
    for i,row in enumerate(current.values(),1):
        prior = old.get(row['number'])
        if prior and (prior['createdAt']!=row['createdAt'] or prior['updatedAt']>row['updatedAt']):
            raise ValueError("Inconsistent issue history.")
        if not prior:
            change = 'new' if stamp(row['createdAt'])>start else 'first_seen'
        elif prior['state']!=row['state']:
            change = 'closed' if row['state']=='CLOSED' else 'reopened'
        else:
            change = 'updated' if prior!=row else 'unchanged'
        age = (end-stamp(row['updatedAt'])).days
        rows.append(dict(row=i,change=change,open=row['state']=='OPEN',
                         idle_days=age,stale=row['state']=='OPEN' and age>=days))
    missing = sum(n not in current for n in old)
    return dict(previous_open=sum(r['state']=='OPEN' for r in old.values()),
                current_open=sum(r['open'] for r in rows), absent=missing,
                threshold_days=days,rows=rows)
