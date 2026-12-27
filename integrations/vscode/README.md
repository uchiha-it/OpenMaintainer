# OpenMaintainer Local

For VS Code 1.85 or later. Open the Command Palette and run
**OpenMaintainer: Check Root Documents**. The command opens an unsaved Markdown
preview for all local workspace folders in Explorer order. It checks root filenames
for README, license, contributing, security and changelog documents, including
COPYING and HISTORY aliases. It skips remote URIs and symlink entries.
It does not read file contents, run shell commands or access the network.

To run from the repository root with the VS Code CLI:

```sh
node --test integrations/vscode/extension.test.js
code --extensionDevelopmentPath="$PWD/integrations/vscode" .
```

To install a locally packaged build instead, choose **Extensions: Install from VSIX**
and select the reviewed .vsix file. The local publisher identifier is not a verified
Marketplace identity. To remove the preview build, uninstall OpenMaintainer Local.

Build an unsigned local package from the repository root with
`python scripts/editor_package.py openmaintainer-local-0.2.1.vsix`.
Use a new output path. The script refuses to overwrite an existing file.

The preview follows the editor locale (French or English fallback).
File markers such as README remain unchanged in all two languages.
