"""Evaluate retrieval using a small fixed synthetic corpus, independently of UI labels."""
import os
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
fixtures=json.loads((root/'ml/studio-evaluation.json').read_text(encoding='utf8'))
training=json.loads((root/'ml/assistant.json').read_text(encoding='utf8'))
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    p=b.new_page()
    p.goto((root/'OpenMaintainer.html').as_uri())
    for task,entries in fixtures.items():
        examples={text for rows in training[task].values() for text in rows}
        assert not any(text in examples for _,text in entries)
        results=p.evaluate('([task,rows])=>rows.map(([label,text])=>predict[task](text))',[task,entries])
        matched=sum(guess==expected for guess,(expected,_) in zip(results,entries))
        unknown=results.count('unknown')
        print(f'{task}: {matched}/{len(entries)} matched including expected abstentions, {unknown} total abstentions')
    b.close()
