# OpenMaintainer 2.1 | Project workspace

## Quick tour

Choose English. Project opens on a synthetic parcel helper. Pick a function and compare its structural findings with the inferred test strategy. Use Tests to export Python or JavaScript checks. API docs creates a Markdown reference. Release prepares a draft from change titles. The assistant accepts short questions about seven topics. Privacy shows the scoring rubric, data scope and reset controls.

### Local Python sources

Use a trusted installation from a separate directory. The examples below assume the source package is your working directory. You can substitute `python OpenMaintainer.pyz` for `python -m openmaintainer` with the portable archive in the release bundle.

```sh
python -m openmaintainer studio examples/studio
python -m openmaintainer studio examples/studio --source --symbols --examples > project.json
```

Open project → enable source, names and examples → Python or GitHub report → select project.json. Keep this output private. Python reports include Python functions only. Open the built-in example to see both languages. For your own project provide its directory instead of examples/studio. Do not point the tool at secrets or production credentials.

| Switch | Extra access |
| --- | --- |
| No switches | Inventory and document markers, no source contents |
| --source | Top-level Python function measurements including count of parameters and decision nodes |
| --symbols | Relative module paths and function names, requires --source |
| --examples | Literal doctest cases, requires --source and --symbols |
| --subjects | GitHub mode only, includes up to 50 first lines of commit messages |

The browser has a second consent step. A report cannot restore details omitted by the CLI. No source snippets, imports from the target or arbitrary project execution occur during analysis. If a report includes symbols, contract values or commit subjects, it can contain sensitive material.

### GitHub read-only integration

The browser never calls GitHub. This optional command only reads public repositories from api.github.com through anonymous GET requests. Replace OWNER/REPO with a **public** project. The repository name, requested resource paths and normal connection metadata reach GitHub. Do not supply a token. You can skip this step entirely.

```sh
python -m openmaintainer github OWNER/REPO --allow-network > inventory.json
python -m openmaintainer github OWNER/REPO --allow-network --source --symbols --subjects > review.json
```

Import the report into the dashboard. Select the change-subject permission to populate Release. The reader checks public visibility and pins files and commits to the default branch HEAD it observed. No OAuth, private repositories, writes or publishing operations are included. Rate limits and connection errors can stop a scan. Remote reads are capped at 12 eligible Python blobs. Results for a large repository can be partial. No data from the local project is attached to GitHub requests.

### JavaScript files

Choose a folder if supported or individual files. Allow source reading for ECMAScript 2024 modules (.js and .mjs). The bundled Acorn 8.15.0 parser handles top-level functions and arrow assignments. Scans count selected files only. Single-file selection cannot reconstruct the parent directories. Tests target named exports in ESM projects. JSX, TypeScript, CommonJS, class methods, dynamic exports and other languages are outside this version's contract.

### Scoring and review

The heuristic health rubric gives 8 points each for root README, LICENSE, SECURITY, CONTRIBUTING and CHANGELOG markers, plus 20 for detected test files. When supported functions are available, up to 20 points each measure the proportion with documentation and the proportion within all three structural thresholds. A review is suggested for functions with at least four decision nodes, five parameters or over 45 lines. Missing descriptions are also reported. Each mark is evidence to inspect. The score does not measure correctness, completeness, test coverage, safety or popularity. Excluded files, parse errors and selected subsets change what can be measured. Compare only like scopes.

### Generating tests

For Python use a sync, top-level function with doctest examples in its docstring, following examples/studio/metrics.py. The module must have an importable relative path. For JavaScript use named sync exports with JSDoc examples like `@example shippingBand(0) => "local"`. Only small literal values are supported. Review every result. Unsupported inputs, async functions and generators may need manual tests. The Tests view offers up to three candidate inputs for recognized one-parameter roles. Enter the expected result yourself. Adding or removing a case changes only the current workspace. Cases may include raw values.

Tests import project modules when **you** run them. Inspect the project and generated files first. Only run these checks in an isolated environment you trust. Put generated files at the matching import root. For a src layout, select the import root when preparing the report. JavaScript .js modules require an ESM package. The synthetic example uses a module-capable Node runtime. No generated code is run by the dashboard.

### Documents and release notes

Generated documentation lists supported function names or aliases, locations, parameter counts, inferred roles, testing guidance and any enabled examples. Edit and verify the draft before use. Existing text outside the single pair of om:api markers is preserved. A Markdown previewer may interpret markup in any user-supplied text. Treat exports as private until reviewed.

The release editor accepts up to 200 one-line subjects, 500 characters each. It recognizes common Conventional Commit prefixes, flags explicit breaking changes and uses the bundled retrieval model on untagged titles. Ambiguous items go to Needs review. The editor cannot infer breaking changes from a full diff. Change grouping replaces the draft. Download manual edits before navigating away. This tool neither tags nor publishes a release.

### Limits and privacy

Local scans consider at most 10,000 entries and 100 eligible source files. Files are limited to 128 KiB and the aggregate source budget to 2 MiB. The dashboard takes at most 400 functions per workspace. Browser report imports are capped at 8 MiB. Some reserved file names, hidden and generated paths are excluded. Missing observations are not evidence of absence. Model advice is approximate. Use the summary export for aggregate figures. In contrast, code, docs, changes, snapshots and private reports can expose project details.
