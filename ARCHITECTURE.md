# Architecture

## Issue and repository inventory tools

```text
User-selected local directory              User-supplied Markdown
            |                                        |
      bounded inventory                    heading/keyword heuristic
            |                                        |
            +---------- structured report -----------+
                                |
                         JSON or Markdown
                                |
                         Human review
```

- `openmaintainer/batch.py` validates a bounded JSON array and aggregates the same per-issue classifier by input position. The CLI emits output only after all rows pass validation.
- `openmaintainer/report.py`: independent, deterministic inventory and issue report functions.
- `openmaintainer/sections.py` handles multilingual recognition and placeholder filtering. See `tests/test_triage.py` for regression and privacy checks.
- `openmaintainer/cli.py`: validates command-line input, bounds issue reads, selects output format and returns an explicit status code.
- `tests/test_reports.py`: standard-library unit and CLI integration tests.
- `examples/bug-report.md`: synthetic example.

The inventory uses directory entries and filename extensions only; repository file contents are not opened. It skips symbolic links and typical generated/dependency directories. The issue triage examines only the provided text, recognizes a small set of English and French headings and reports whether their sections appear populated. A local classifier can suggest a category for unmatched titles. The optional github subcommand is the sole external reader.

## Planned, not implemented

1. Improve issue schemas and multilingual support.
2. Extend change grouping to more languages.
3. Provide structured maintainer feedback and reproducible evaluation datasets.
4. Expand test generation beyond supported literal contracts.
5. Evaluate maintainability, report accuracy and practical usefulness with consenting downstream maintainers.

Production execution, autonomous actions, repository write access and model-based investigation are not part of this prototype.

## Principles

- Model-agnostic and human-in-the-loop.
- No silent repository changes.
- Explicit uncertainty, testable behavior and bounded input.
- Treat repository content as untrusted.
- Report actual adoption and evaluation results accurately.

## Offline interface

The static browser build embeds the example queue, normalized headings, title vocabulary and limits from Python. JavaScript implements its own parser. The sample is checked against the Python version. Unicode normalization, line handling and malformed input can differ. Browser JSON parsing keeps the last duplicate key. Use the CLI when strict duplicate-key rejection matters. No server or runtime bridge is used.

## Local inference

The browser embeds the weights from openmaintainer/model.json via ui/build.py.
Python loads the packaged JSON on first use. The rule-based report remains
independent. The browser recomputes the checklist after manual acceptance.
The CLI returns suggestions separately and leaves exit checks unchanged.
See MODEL.md for data boundaries, reproducibility and evaluation.

## Period review

openmaintainer/review.py and ui/review.js index earlier rows by number. Comparison is linear in the total number of issues. Both implementations use UTC capture times and preserve later row order. ui/verify.py checks parity against the synthetic before and after files. The review desk and issue triage tab use independent in-memory data.

## Project workspace

The Python CLI produces bounded schema openmaintainer/2.1 measurements. studio.py reads syntax trees only with --source. public_repo.py pins anonymous GitHub reads to one revision. ui/engine.js processes selected JavaScript with bundled Acorn and fits small text retrieval models from synthetic examples. ui/studio.js controls the interface, privacy choices, artifact drafts and aggregate export. ui/build.py embeds resources, models, parser and license into the offline page. The CLI dashboard command copies that page without overwriting a file. Technical scope is documented in STUDIO.md.
