"""Evaluate suggestions separately from automatic rules."""
from pathlib import Path
import sys
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from openmaintainer.local_ai import suggest
from openmaintainer.report import triage_issue

training = set((root/'ml/training.txt').read_text(encoding='utf8').splitlines())
rows = (root/'ml/evaluation.txt').read_text(encoding='utf8').splitlines()
offered = correct = skipped = unknown = false_offer = 0
for line in rows:
    expected, title = line.split('|',1)
    assert title not in training
    if triage_issue(title)['suggested_category'] != 'unclassified':
        skipped += 1
        continue
    result = suggest(title)
    unknown += expected == 'unclassified'
    if result:
        offered += 1
        correct += result == expected
        false_offer += expected == 'unclassified'
print(f'{len(rows)} synthetic titles | {skipped} handled by rules | {offered} suggestions | '
      f'{correct} matched | {offered-correct} mismatched | {len(rows)-skipped-offered} abstentions')
print(f'{false_offer} suggestions on {unknown} deliberately ambiguous titles')
