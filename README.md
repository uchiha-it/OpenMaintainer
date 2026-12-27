# OpenMaintainer

Review a project, triage issues and prepare a release without uploading your local code. OpenMaintainer combines a standalone browser dashboard with a Python command-line tool. You review the output and decide what to share.

**[Release 3.0.1](https://github.com/uchiha-it/OpenMaintainer/releases/tag/v3.0.1)** · [Getting started](START.md) · [CLI guide](CLI.md) · [Privacy](SECURITY.md) · [Apache 2.0](LICENSE)

## Try it in one minute

1. [Download the source ZIP](https://github.com/uchiha-it/OpenMaintainer/archive/refs/tags/v3.0.1.zip), extract it and open **OpenMaintainer.html** in a modern browser. You can also open [the dashboard file](OpenMaintainer.html) on GitHub and select **Download raw file**.
2. In **Local code review**, choose English and set the example as a baseline. Replace `==` with `===` and select **Review**. The count drops by one. Compare the number and string cases in the test draft.
3. Download the HTML summary or print it to PDF. Disable print headers and footers to keep local paths out of the PDF.
4. Scroll to the project workspace and select **English** there. The dashboard opens on a synthetic project. Select **is_visible** to see why its branching and parameter count warrant a closer look.
5. Open **Tests** and select **clamp_score**. Compare the proposed test cases with the documented inputs and expected results.
6. Open **Privacy** to see how the score was calculated and which information the dashboard used.

The browser demo needs no installation, account or API key.

### Démarrage en français

Ouvrez **OpenMaintainer.html**, choisissez **Français**, puis **Définir la référence**. Remplacez `==` par `===` dans l’exemple et cliquez sur **Analyser**. Comparez les deux tests proposés. Pour le PDF, désactivez les en-têtes et pieds de page afin de masquer le chemin local.

## Choose a workspace

| Workspace | What you bring | What you get |
| --- | --- | --- |
| [Local review](RELEASE.md) | A single file or pasted code | Line findings, baseline deltas, HTML and print output |
| [Project](STUDIO.md) | JavaScript modules or a Python project report | A scored review, proposed tests, an API reference and release drafts |
| [Period review](REVIEW.md) | Two dated exports from the same project | New, reopened and inactive issues, plus a Markdown checklist |
| [Issue triage](WORKFLOW.md) | A local queue of up to 250 issues | Missing information, potential duplicates and editable replies |

Local review supports English and French. The same languages are available for project review, issue triage and draft replies. In **Issue triage**, choose **Workflow demo** to compare rows 1 and 5. A reviewer can dismiss a suggested match. OpenMaintainer never merges issues or posts replies.

## Run the CLI

Use Python 3.10 or later from the extracted source directory. The CLI runs on the Python standard library.

```sh
python -m openmaintainer --version
python -m openmaintainer inspect .
python -m openmaintainer batch examples/queue.json --ai
python -m openmaintainer compare examples/before.json examples/after.json
```

For Python function analysis, try the bundled example first.

```sh
python -m openmaintainer studio examples/studio --source --symbols --examples > project.json
```

In **Open project**, enable source analysis, names and examples, then choose **Python or GitHub report** and select the JSON file. Each permission controls which details appear in the workspace.

## Data and review boundaries

- **Local by default.** The browser works offline. The optional CLI `github` command requires `--allow-network` and makes anonymous read-only requests for public repositories.
- **Control the output.** The project summary omits source text and symbol names. Detailed reports, snapshots, tests and drafts can contain private data. Keep them outside version control.
- **Review before running.** Analysis does not execute inspected modules. Running generated tests imports project code. Check the tests and dependencies in a trusted environment first.
- **Interpret results in context.** The score uses observable maintenance signals. The assistant matches a limited set of project questions. Neither establishes correctness or actual test coverage.

## Compare changes before release

The 2.2 CLI can [compare inventory reports](CLI.md#compare-inventory-reports-cli-22)
from two checkouts. It flags missing root documentation and fewer likely test files.
An incomplete scan produces an inconclusive result instead of an apparent deletion.

## Integrations

[Run a GitHub Action or check root documents in VS Code](INTEGRATIONS.md).
Both integrations are available in the source tree. The source ZIP includes both integrations, the dashboard and the CLI.

[Choose a first task](CONTRIBUTING.md#a-first-contribution) or
[share a trial result](https://github.com/uchiha-it/OpenMaintainer/issues/new?template=field-test.yml)
using invented data. We welcome feedback in English and French.

## Verification and contribution

```sh
python -m unittest discover -s tests
python ml/evaluate.py
```

See [validation results](VALIDATION.md) for the tested environments and browser checks, and [the model card](MODEL.md) for synthetic evaluation results and limitations. To build the portable CLI and wheel, follow [the packaging guide](START.md).

[Contributing](CONTRIBUTING.md) · [Architecture](ARCHITECTURE.md) · [Changelog](CHANGELOG.md) · [Release notes](RELEASE.md) · [Roadmap](ROADMAP.md)
