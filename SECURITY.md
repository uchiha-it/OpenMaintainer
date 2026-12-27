# Security and privacy

OpenMaintainer 3.0.1 is a maintenance assistant. Read STUDIO.md before enabling access.

## Current boundary

- Inventory operates on a user-selected local directory. It counts filenames/extensions, not file contents, and skips encountered symbolic links.
- Issue triage processes an explicitly supplied UTF-8 text file or standard input, with a 64 KiB limit.
- The browser and ordinary CLI analysis do not contact external services. Only the github command with --allow-network requests public data. No credentials, remote model calls, posting or automatic merging.
- Reports are advisory and do not identify vulnerabilities, verify bugs, or assess actual test coverage.

## Keeping local work private

- The CLI checks input path components for symbolic links before reading. Keep the directory stable throughout the scan.
- Routine argument and file errors omit input values. Issue triage summaries omit issue text and absolute paths but may reveal project characteristics such as languages, known manifests and counts. Review output before sharing.
- Prefer standard input for sensitive filenames. Shell history and terminal logs are outside the program's control.
- Ignore rules for local environment files, key files and private folders only reduce accidental staging. They cannot protect tracked files or detect embedded secrets. Keep credentials outside the project.
- Run from a trusted copy of this package, outside the directory being inspected if that directory is untrusted.

## Limitations

The inventory is not a hardened filesystem sandbox. Use it on a stable local directory you own or are authorized to inspect; concurrent adversarial file-system changes are outside the prototype's threat model. Do not process sensitive information or production credentials. Skipped files, access errors, scan caps and heuristics can limit report completeness. The project has not been independently security-audited.

Please report security or privacy concerns to the repository owner privately via an appropriate contact method. Avoid publishing secrets, personal data or sensitive reproduction details.

## Batch privacy

Exports may contain names, links and private reports. Keep them outside this project
or in a local private directory. Supply only title and body, remove identifying text
before processing and use a trusted, stable file. Data is processed in memory.
Output includes counts and original row positions, which someone with the input can
link back to reports. This is data minimization and does not guarantee anonymity.

## Browser review

The single HTML file contains inline code including Acorn 8.15.0 under the bundled MIT license.
The page does not request network access or use web storage. Open only trusted
copies. Do not use real confidential data for a demonstration. Raw text becomes
visible when opening the review dialog. Browser extensions, download history,
OS backups and screen sharing are outside this tool's control. Exported files
remain on disk. Closing the tab discards the working copy.

## Local classification

The prototype uses bundled numeric weights. It never sends titles to an inference endpoint or learns from imported files. In the UI the feature starts enabled and can be switched off. The CLI requires --ai. Keep the same precautions for source text, downloaded reports and untrusted browser extensions. Reviewing a suggestion is always a local action.

### Workflow privacy

Opening a candidate comparison shows both raw titles on screen. Titles are rendered as text. Drafts do not insert issue contents. Draft edits are discarded on language change or close. The time trial uses synthetic titles exclusively and requires opt-in. Its results are never included in queue exports. Exported analytics include aggregate candidate and priority counts. Per-row classifications and missing fields may still be sensitive. No local tool can prevent screenshots, browser extensions or manual sharing.

## Snapshot handling

Snapshot files contain raw issue text, numbers, states, dates and the project alias. Keep them and the original exports outside version control and shared folders. The browser reveals imported text only on explicit inspection. Plans omit issue text but include review decisions and row positions, which may still be sensitive. Use trusted JSON with unique keys. See REVIEW.md for limitations.

## Project workspace

The default inventory uses names. With consent, studio reads eligible Python files and the browser reads selected JavaScript files. Neither imports target modules during analysis. A public GitHub query reveals the repository, requested resources and ordinary connection metadata to GitHub. It does not send a local project. No credentials are accepted by this integration.

Use only trusted, bounded input. Source parsing is not isolated in a hardened sandbox. Exclusions reduce accidental exposure but cannot identify all sensitive files. Browser report imports parse the entire file before applying display controls. Aggregate reports may reveal characteristics of a project. Documentation, test exports, release notes, raw snapshots and project JSON can contain names, text and example values. Review before sharing. Downloaded copies remain after you clear the dashboard. Browser extensions, spell checking, OS backups and terminal history are outside the app's control.

Running generated tests imports real project code. Only do so after reviewing the generated code and all imported modules in an appropriate isolated test environment. OpenMaintainer does not execute these tests automatically.
