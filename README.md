# OpenMaintainer

**Read-only, human-reviewed maintenance reports for open-source projects.**

> **Status:** v0.1.0 prototype — not a production-ready release  
> **License:** Apache License 2.0  
> **Repository owner:** [@uchiha-it](https://github.com/uchiha-it)

OpenMaintainer is an open-source initiative to reduce repetitive software maintenance work while keeping technical judgment and decisions with humans. The first prototype helps maintainers inventory local repositories and assess whether bug reports include the information needed for a useful investigation.

## What works today

- **Repository inventory:** counts observed files and recognized language extensions, recognizes root-level project documents and build manifests, and detects potential test files using filename heuristics.
- **Issue triage:** classifies a supplied Markdown issue using simple English heuristics; flags missing sections in possible bug reports and suggests maintainer next steps.
- **Portable reports:** Markdown for people, JSON for tool integrations.
- **Read-only:** no repository modifications, model calls, credentials, network requests, execution of inspected code, or automatic GitHub actions.

The prototype uses Python's standard library only at runtime. It is deterministic and is not yet an AI-powered investigation or repository-wide code review system.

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

Supply a UTF-8 Markdown file, or use `-` for standard input. Issue text is limited to 64 KiB and is not echoed. For likely bug reports, the prototype checks whether recognized headings for environment, reproduction steps, expected behavior, and actual behavior contain non-placeholder text.

Reports are advisory: a section's presence does not establish that a claim is true, technically sound or sufficient. English heading and keyword matching may misclassify issues or miss differently formatted reports. The prototype never determines severity, validates a bug, proposes an exploit, or assigns labels automatically.

## Tests and evaluation

Run the standard-library unit and CLI integration tests with:

```sh
python -m unittest discover -s tests -v
```

The tests cover file/document detection, skipped directories and symlinks, limits, issue classification, placeholders, comment handling, Markdown/JSON output and CLI input errors. They do not demonstrate performance at ecosystem scale or production readiness. The sample in `examples/` is synthetic, not a real downstream user or reported bug.

We welcome independently reproducible feedback and useful contributions. There are no claimed production deployments, download totals, external contributors or adoption figures. Future evidence of impact will be reported only when it exists.

## Development direction

The longer-term goal is maintainer tooling that can summarize repository work, organize reports, help prepare regression tests and review proposed changes, with human review and clear limitations. See [ROADMAP.md](ROADMAP.md) and [ARCHITECTURE.md](ARCHITECTURE.md) for the distinction between working functionality and future work.

Development is model-agnostic; coding assistants may assist with implementation, tests and documentation. They are not required to execute the current prototype.

- No automatic merging or posting.
- Evidence and human judgment before action.
- No use of production credentials for the prototype.
- No execution of untrusted repository code.
- Transparent limitations and meaningful evaluation.

See [SECURITY.md](SECURITY.md) before using the prototype, and [CONTRIBUTING.md](CONTRIBUTING.md) for contribution guidelines.

## License

Apache License 2.0 — see [LICENSE](LICENSE).
