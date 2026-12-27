# Command-line guide

## Quick start

Requires Python 3.10 or higher. From this repository's root:

```sh
python -m openmaintainer --help
python -m openmaintainer inspect .
python -m openmaintainer triage examples/bug-report.md --format json
python -m unittest discover -s tests -v
```

The package may also be installed locally using `python -m pip install .` (build dependencies may need network access); that provides the `openmaintainer` command.

### Repository reports

```sh
python -m openmaintainer inspect /path/to/project --format json
```

Reports describe observed files, not their contents. Dot directories other than `.github`, common build/dependency directories, symbolic links, and non-regular files are skipped. A scan is limited to 20,000 directory entries and 30 nested directory levels, with lower configurable entry limits via `--max-entries`. A stopped scan is marked partial. Document detection is restricted to root-level files.

### Issue triage

```sh
python -m openmaintainer triage examples/bug-report.md
```

Supply a UTF-8 Markdown file, or use `-` for standard input. Issue text is limited to 64 KiB and is not echoed. For likely bug reports, OpenMaintainer checks whether recognized headings for environment, reproduction steps, expected behavior, and actual behavior contain non-placeholder text.

Reports are advisory: a section's presence does not establish that a claim is true, technically sound or sufficient. Multilingual heading and keyword matching may misclassify issues or miss differently formatted reports. OpenMaintainer never determines severity, validates a bug, proposes an exploit, or assigns labels automatically.

### Offline checks

```sh
python -m openmaintainer triage examples/bug-report.md --check
python -m openmaintainer triage examples/bug-fr.md --check --format json
```

With `--check`, exit 1 means a possible bug has missing sections, 2 indicates an input or command error and 0 means no missing bug sections were flagged. Unclassified reports can also return 0. Without the flag, incomplete reports remain advisory.

## Review a queue offline

```sh
python -m openmaintainer batch examples/queue.json
python -m openmaintainer batch examples/queue.json --format json --check
```

The first command exits 0. The second intentionally exits 1 for row 2.
See the [expected Markdown report](examples/queue-report.md).

Use an existing local JSON export with the shape of GitHub CLI issue lists
(standard title and body fields). No account, API key or network is needed.
For standard input use `batch -`. Keep the original order when matching rows.

```json
[{"title":"Bug in export","body":"## Environment\nLinux"},{"title":"Feature request"}]
```

- Supply one UTF-8 JSON array up to 1 MiB and 250 issues. Each title, one newline and body together must fit in 64 KiB.
- Each issue needs a nonempty single-line title. A missing or null body counts as empty. Extra fields are ignored. Exclude pull requests and duplicate keys.
- Row positions start at 1. Repeated records count separately. Input errors return 2 without a partial report.
- Incomplete possible bugs trigger exit 1 only with `--check`. Always review unclassified rows even when the check passes.
- This tool reads an existing file and prints a report. It never contacts authors or changes issues.

See [STUDIO.md](STUDIO.md) for source analysis and public repository reads. See [REVIEW.md](REVIEW.md) for snapshots and comparisons.

## Compare inventory reports (CLI 2.2)

Save the two reports **outside** the scanned tree. Run these commands from a
directory containing two checkouts of the same project with identical scan settings.

```sh
openmaintainer inspect ./base --format json > before.inventory.json
openmaintainer inspect ./candidate --format json > after.inventory.json
openmaintainer inventory-diff before.inventory.json after.inventory.json --check
```

With `--check`, an exit code of 1 requests review when a root document disappears
or the number of likely test files falls. Code 3 means at least one scan was truncated
or encountered unreadable entries. In that case all deltas are null. Code 2 indicates
an invalid input. Otherwise the exit code is 0. Without `--check`, inspect the JSON
status instead. One input can be `-` for stdin.

Reports do not carry a project identity. Choose comparable roots and the same CLI
version yourself. Filename counts cannot establish coverage or prove deletion.
