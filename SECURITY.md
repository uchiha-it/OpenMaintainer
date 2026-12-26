# Security and privacy

OpenMaintainer v0.1.0 is a prototype, not a production-ready security product.

## Current boundary

- Inventory operates on a user-selected local directory. It counts filenames/extensions, not file contents, and skips encountered symbolic links.
- Issue triage processes an explicitly supplied UTF-8 text file or standard input, with a 64 KiB limit.
- No network requests, API credentials, model calls, repository modifications, posting, code execution or automatic merging.
- Reports are advisory and do not identify vulnerabilities, verify bugs, or assess actual test coverage.

## Limitations

The inventory is not a hardened filesystem sandbox. Use it on a stable local directory you own or are authorized to inspect; concurrent adversarial file-system changes are outside the prototype's threat model. Do not process sensitive information or production credentials. Skipped files, access errors, scan caps and heuristics can limit report completeness. The project has not been independently security-audited.

Please report security or privacy concerns to the repository owner privately via an appropriate contact method. Avoid publishing secrets, personal data or sensitive reproduction details.
