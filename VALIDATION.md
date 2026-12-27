# Local verification and reproducibility

Run from the source root in a development environment.

```sh
python ui/build.py
python -m unittest discover -s tests
node --test ui/checks.test.js integrations/vscode/extension.test.js
node ui/benchmark.js
python ml/evaluate.py
python ui/verify.py
python ui/verify_studio.py
python ui/evaluate_studio.py
```

The browser checks require Playwright for Python and Chromium. Set CHROMIUM to a browser executable if needed. The generated-test check also needs Node.js with node:test support and uses only the synthetic sample in a temporary directory. It does not run user project code. GitHub unit tests use synthetic responses. Network access is not required for these checks.

## Local release evidence

- 101 Python checks and eight Node.js checks.
- The classifier matched 16 of 24 synthetic titles and abstained on eight, including all six ambiguous titles.
- Browser checks are separate and require a working Chromium installation.

## Before public distribution

Review the public file list, packaged notices and documentation. Keep the development and distribution directories separate. Rebuild and verify the artifacts from a clean checkout. Windows, macOS, Safari, Firefox, real phones and Python 3.10/3.11 were not independently exercised. No third-party audit or real-world usability study has been performed.

The synthetic benchmark measures parsing and checks on repeated statements after one warm-up, using ten samples per size. It excludes rendering. The Node test uses a small DOM fixture and does not verify browser layout or PDF output.
