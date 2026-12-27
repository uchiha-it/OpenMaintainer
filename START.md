# OpenMaintainer 3.0.1

## Portable users

If you downloaded the GitHub source archive, use the source instructions below. The portable archive can be built locally.

Open OpenMaintainer.html in your browser. To try the CLI, extract the entire portable archive and run with Python 3.10 or later:

```sh
python OpenMaintainer.pyz --version
python OpenMaintainer.pyz studio examples/studio --source --symbols --examples > project.json
```

Open the generated project.json with the report picker in the dashboard. Enable the matching permissions to see function names and examples. Keep the report private.

For optional offline installation in a dedicated virtual environment, run:

```sh
python -m pip install --no-index --no-deps openmaintainer-3.0.1-py3-none-any.whl
python -m openmaintainer dashboard MyLocalCopy.html
```

## Source users

Run `python -m openmaintainer --help` from the source root. Read STUDIO.md and VALIDATION.md. With setuptools 77.0.3+ and wheel installed, use `python scripts/package.py dist` to create local distribution files in a new or empty directory. The source package is the version intended for repository review. Keep built wheels, test outputs, private reports and local artifacts out of source control.
