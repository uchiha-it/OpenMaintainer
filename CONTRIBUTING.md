# Contributing to OpenMaintainer

Thank you for your interest. OpenMaintainer is an early-stage open-source project. Help with usability, test cases, issue-format support, documentation and evaluation is welcome.

## Development

Python 3.10+ is required. From the repository root:

```sh
python -m unittest discover -s tests -v
python -m openmaintainer inspect .
python -m openmaintainer triage examples/bug-report.md
```

No third-party runtime dependencies are required for the current prototype.

## Proposed changes

1. Discuss substantive enhancements or bug reports with maintainers.
2. Use a small, reviewable branch and document the reason for the change.
3. Add or update tests that exercise the behavior.
4. Run the tests and review the results before proposing a pull request.
5. Explain remaining limitations; do not claim unsupported metrics or readiness.

Keep reports advisory, avoid introducing automatic repository writes, and treat supplied repository information as untrusted. Use synthetic or explicitly permitted examples; do not include secrets or personal data. Do not create trivial contributions or artificial activity just to inflate metrics.

See [SECURITY.md](SECURITY.md) for limitations.
