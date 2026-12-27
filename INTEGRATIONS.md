# Try OpenMaintainer in your workflow

These integrations are available from the main branch. The v2.1.0 archive predates them.
Neither integration sends telemetry. The editor checks only root documentation.
The action also counts likely test files and reports incomplete scans.

## GitHub Actions

Use a Linux runner with Bash and Python 3.10 or later on PATH. Check out the target
repository first. Pin both actions to reviewed full commit hashes. Replace the release tag below with its verified commit hash for production. Review them before running.

```yaml
name: Inventory
on: [pull_request, workflow_dispatch]
permissions:
  contents: read
jobs:
  inventory:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1
        with:
          persist-credentials: false
      - id: inspect
        uses: uchiha-it/OpenMaintainer@v3.0.1
```

Read the run summary. A missing file is a prompt to check documentation, not a failing build.
The outputs are `files`, `test-files` and `partial` (true or false). The scan skips
symlinks and common build directories and examines at most 20,000 entries.
The runner sees your checkout. Anyone who can view the run summary can see the counts
and the document checklist. The action has no token input and makes no API calls.

## VS Code

Open the source checkout and follow the [extension guide](integrations/vscode/README.md).
Try a folder containing README.md and COPYING. The preview should identify contributing,
security and changelog as missing. The extension never opens the files.

## Local Python distribution

With setuptools 77.0.3+ and wheel available, run `python scripts/package.py dist` in a
clean checkout. The portable ZIP includes the wheel. Extract it, then install that
wheel in a fresh virtual environment with `python -m pip install --no-index --no-deps openmaintainer-3.0.1-py3-none-any.whl`.
Run `openmaintainer inspect .` on a synthetic folder. No registry account is needed.

## Give feedback

[Report one trial](https://github.com/uchiha-it/OpenMaintainer/issues/new?template=field-test.yml).
Describe the decision you needed to make and whether the report helped.
Replace any real project details with a minimal invented example. No screenshots,
contact information, repository URL or logs are necessary. GitHub issues are public.
