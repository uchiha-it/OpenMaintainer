# Contributing to OpenMaintainer

Thank you for your interest. OpenMaintainer is an early-stage open-source project. Help with usability, test cases, issue-format support, documentation and evaluation is welcome.

## Development

Python 3.10+ is required. From the repository root:

```sh
python -m unittest discover -s tests -v
python -m openmaintainer inspect .
python -m openmaintainer triage examples/bug-report.md
```

The Python runtime uses the standard library. The browser bundles Acorn. See VALIDATION.md for development tools and browser tests. Rebuild both HTML copies with python ui/build.py before packaging.

## Proposed changes

1. Discuss substantive enhancements or bug reports with maintainers.
2. Use a small, reviewable branch and document the reason for the change.
3. Add or update tests that exercise the behavior.
4. Run the tests and review the results before proposing a pull request.
5. Explain remaining limitations; do not claim unsupported metrics or readiness.

Keep reports advisory, avoid introducing automatic repository writes, and treat supplied repository information as untrusted. Use synthetic or explicitly permitted examples; do not include secrets or personal data. Do not create trivial contributions or artificial activity just to inflate metrics.

See [SECURITY.md](SECURITY.md) for limitations.

## A first contribution

[Browse beginner tasks](https://github.com/uchiha-it/OpenMaintainer/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22).
Pick one reproducible case. Before changing code, run the smallest relevant check.
A contribution can be a test, an accessibility improvement, or a correction to the guide.
No real repository export is needed.

| Area | Starting point | Check |
| --- | --- | --- |
| English and French issue parsing | `openmaintainer/sections.py` and `examples/bug-report.md` | `python -m unittest discover -s tests -p test_triage.py` |
| Inventory | `openmaintainer/report.py` | `python -m unittest discover -s tests -p test_reports.py` |
| GitHub Action | `integrations/inventory.py` | `python -m unittest discover -s tests -p test_action.py` |
| Editor | `integrations/vscode/extension.js` | `node --test integrations/vscode/extension.test.js` |

Use a fork and a short branch. Submit a focused pull request with a synthetic example,
the expected behavior and test output. Check your Git author name and use the
GitHub-provided noreply address if you want to keep your email private.
Keep generated reports out of the diff. A maintainer reviews each change for
correctness, compatibility and privacy before deciding whether to merge it.

### Français

Choisissez un cas précis et reproduisez-le avec des données fictives. Décrivez
le résultat attendu et le résultat observé. Les retours en français sont bienvenus.
Retirez les adresses, les chemins locaux et les informations privées.
