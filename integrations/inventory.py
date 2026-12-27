"""Action adapter. Load only the action's own package and the standard library."""
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from openmaintainer.report import inspect_repository


def run(workspace, output, summary):
    report = inspect_repository(workspace)
    partial = report['truncated'] or report['unreadable_entries'] > 0
    counts = {'files': report['files'], 'test-files': report['test_files_detected'],
              'partial': str(partial).lower()}
    output.write(''.join(f'{key}={value}\n' for key, value in counts.items()))
    summary.write('## OpenMaintainer inventory\n\n')
    summary.write(f"Files observed: {counts['files']} · Likely tests: {counts['test-files']}\n\n")
    if partial:
        summary.write('**Partial inventory.** Some entries could not be checked.\n\n')
    summary.write('| Root document | Observed |\n|---|---|\n')
    for key, observed in report['root_documents'].items():
        summary.write(f"| {key.upper()} | {'Yes' if observed else 'No'} |\n")
    summary.write('\nFilename checks only. Tests were not run. Symlinks and excluded directories are skipped.\n')


if __name__ == '__main__':
    with open(os.environ['GITHUB_OUTPUT'], 'a', encoding='utf-8') as out, \
            open(os.environ['GITHUB_STEP_SUMMARY'], 'a', encoding='utf-8') as summary:
        run(Path(os.environ['GITHUB_WORKSPACE']), out, summary)
