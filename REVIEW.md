# Period review

## Inputs

Use two exports of the same repository with identical filters and ordering policy, ideally covering all issue states. Each must be a UTF-8 JSON array of at most 250 issues and 1 MiB, with no pull requests. A normalized snapshot must also fit in 1 MiB. Every issue requires a unique positive integer number, a title, OPEN or CLOSED state and createdAt and updatedAt UTC timestamps. The body can be null or omitted. Title plus newline plus body must fit in 64 KiB. Example raw entry:

```json
[{"number":42,"title":"Bug: missing preview","body":null,"state":"OPEN","createdAt":"2026-02-01T11:00:00Z","updatedAt":"2026-02-15T14:20:00Z"}]
```

Use Compare files → Create a snapshot to wrap a local array with a stable project alias and actual capture time. Choose a different alias for each repository. The browser reads local files only. The tool cannot verify project identity independently. Never backdate a capture to simulate historical activity. With only one export, keep it for the next review.

## Python CLI

```sh
python -m openmaintainer compare examples/before.json examples/after.json --days 14
```

For a real export replace the alias, capture time and file path. Create the private directory outside your source repository. This example writes a sensitive file. Use a fresh filename each time.

```sh
python -m openmaintainer snapshot export.json --project demo --at 2026-03-08T12:00:00Z > private-snapshot.json
```

The snapshot command retains titles, bodies, timestamps, state and issue numbers. Other metadata is discarded. The compare command returns JSON with row positions, ages, open state and changes. Raw issue identifiers and original text are omitted. In the browser, export a Markdown checklist grouped by your decisions. Preserve the later snapshot privately so you can map the row positions back. The checklist is a record, not a restorable session.

## Interpretation

The review measures endpoints. It cannot recover intermediate state changes or distinguish an unanswered issue from work discussed elsewhere. An issue is newly created only if its creation time is later than the earlier capture. Older entries first seen in the later snapshot are labeled separately. An item only in the earlier snapshot is absent. An observed transition from open to closed is required for the Closed filter. New entries already closed are still New. Open rows with no update for at least the selected number of full 24-hour periods count as idle. Thresholds use the later capture, not the current time.

Expect six open issues before, seven after, two created, one reopened, two closed, one absent and two idle at fourteen days in the example. The filters can overlap. Changes to the plan never modify the imported files or GitHub. No productivity gains are inferred from the demo.
