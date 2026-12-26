# Architecture

## Implemented in the v0.1.0 prototype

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

- `openmaintainer/report.py`: independent, deterministic inventory and issue report functions.
- `openmaintainer/cli.py`: validates command-line input, bounds issue reads, selects output format and returns an explicit status code.
- `tests/test_reports.py`: standard-library unit and CLI integration tests.
- `examples/bug-report.md`: synthetic example.

The inventory uses directory entries and filename extensions only; repository file contents are not opened. It skips symbolic links and typical generated/dependency directories. The issue triage examines only the provided text, recognizes a small set of English headings and reports whether their sections appear populated. It does not execute a model, infer vulnerabilities, or contact external services.

## Planned, not implemented

1. Improve issue schemas and multilingual support.
2. Add optional documented import of exported issue metadata and maintain explicit data access boundaries.
3. Provide structured maintainer feedback and reproducible evaluation datasets.
4. Explore review and regression-test planning where maintainers can check outputs independently, within clearly authorized environments.
5. Evaluate maintainability, report accuracy and practical usefulness with consenting downstream maintainers.

Production execution, autonomous actions, repository write access and model-based investigation are not part of this prototype.

## Principles

- Model-agnostic and human-in-the-loop.
- No silent repository changes.
- Explicit uncertainty, testable behavior and bounded input.
- Treat repository content as untrusted.
- Report actual adoption and evaluation results accurately.
