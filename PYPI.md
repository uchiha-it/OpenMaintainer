# OpenMaintainer

Inspect repository structure without reading source files, review an issue queue
and draft maintenance reports. Python 3.10 or newer, no runtime dependencies.

After installing the wheel in a virtual environment, try:

```sh
openmaintainer inspect .
openmaintainer inspect . --format json
openmaintainer inventory-diff --help
openmaintainer --help
```

The inventory uses filenames and skips symbolic links. It does not run your tests.
Use the optional GitHub reader only with public projects and explicit network
permission. Review generated output before sharing.

[Source and offline dashboard](https://github.com/uchiha-it/OpenMaintainer) ·
[CLI guide](https://github.com/uchiha-it/OpenMaintainer/blob/main/CLI.md) ·
[Privacy](https://github.com/uchiha-it/OpenMaintainer/blob/main/SECURITY.md)
