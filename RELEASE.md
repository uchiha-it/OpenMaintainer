# OpenMaintainer 3.0.1

The new local review workspace runs in the standalone HTML file. Choose an example, set a baseline, edit and run again. The baseline lasts until cleared or the page closes. Comparisons show count differences by rule for the same language. Equal counts can hide different findings.

- JavaScript modules use Acorn (ECMAScript 2024). Check syntax, conditional assignment and loose equality excluding comparisons with null. Intentional coercion is possible. Verify types before editing.
- All eight formats support text checks for long lines, merge markers and repeated runs of four nonempty trimmed lines with at least 40 combined characters. Comments and strings can match. TypeScript, Python, Java, PHP, Ruby, Rust and Go have text checks only here. The separate Python CLI offers AST inspection.
- The local model suggests test strategies for up to 20 functions. Test drafts use documented examples on named synchronous exports. Review identifiers, values and the placeholder subject.mjs path before running anything.
- The reviewer accepts 120,000 UTF-16 units and 5,000 lines per input. File selection also limits size to 480,000 bytes. Reports list the first 100 findings, with full counts. Browser print can add a local path. Disable headers and footers before sharing.
- The advanced dashboard and CLI keep the 2.1 project report schema. VS Code preview 0.2.1 uses the editor language for French or English.

See [inventory comparison](CLI.md#compare-inventory-reports-cli-22) for command details,
and [integrations](INTEGRATIONS.md) for the GitHub action and VS Code preview.

# OpenMaintainer 2.1.0

## What changed since the public issue-triage preview

- Compare dated issue snapshots, review reopened and inactive reports, and export local decisions.
- Inspect Python and JavaScript functions for maintainability. See the reasons behind each score.
- Prepare test files from documented examples and explicit expectations. Generate an API guide and refresh a marked section of an existing guide.
- Turn change titles into editable release notes. Ask a local assistant about review priorities and measured project data.
- Inspect a public GitHub project using an optional, anonymous read-only command. Control source, names, examples and subjects separately.

Try the bundled synthetic project before opening your own files. Read STUDIO.md and SECURITY.md for supported formats, privacy choices, limits and test execution precautions.

## Distribution

The offline interface contains all assets. Python 3.10+ runs the CLI with the standard library. The source release includes the separate MIT notice for Acorn 8.15.0. This version has no automatic publisher, account connection or telemetry.

The GitHub source archive includes the standalone HTML dashboard. Run `python scripts/package.py dist` with the build dependencies in [START.md](START.md) to produce a portable archive and wheel locally.
