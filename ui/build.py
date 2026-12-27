"""Build the portable interface from the CLI's vocabulary and sample."""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from openmaintainer.sections import HEADINGS, EMPTY, TITLE_PATTERNS
from openmaintainer.batch import MAX_BATCH_BYTES, MAX_ROWS
from openmaintainer.report import MAX_ISSUE_BYTES

from openmaintainer.studio import inspect_local
sample=root/'examples/studio'
project=inspect_local(sample,source=True,symbols=True,examples=True)
data = dict(project=project, javascript=(sample/'status.js').read_text(encoding='utf8'),
            changes=(sample/'changes.txt').read_text(encoding='utf8').splitlines(),
            training=json.loads((root/'ml/assistant.json').read_text(encoding='utf8')),
            before=json.loads((root/'examples/before.json').read_text(encoding='utf8')),
            after=json.loads((root/'examples/after.json').read_text(encoding='utf8')),
            workflow=json.loads((root/'examples/workflow.json').read_text(encoding='utf8')),
            pairs=json.loads((root/'ml/pairs.json').read_text(encoding='utf8')),
            model=json.loads((root/'openmaintainer/model.json').read_text(encoding='utf8')),
            aiSample=json.loads((root/'examples/ai-queue.json').read_text(encoding='utf8')),
            headings=HEADINGS, empty=sorted(EMPTY),
            patterns=[(k,p.pattern.split('(')[1].split(')')[0]) for k,p in TITLE_PATTERNS],
            sample=json.loads((root/'examples/queue.json').read_text(encoding='utf8')),
            limits=[MAX_BATCH_BYTES,MAX_ROWS,MAX_ISSUE_BYTES])
html = (root/'ui/template.html').read_text(encoding='utf8')
html = html.replace('/*STUDIO_CSS*/',(root/'ui/studio.css').read_text(encoding='utf8'))
html = html.replace('<!--STUDIO_HTML-->',(root/'ui/studio.html').read_text(encoding='utf8'))
html = html.replace('/*REVIEW_CSS*/',(root/'ui/review.css').read_text(encoding='utf8'))
html = html.replace('<!--REVIEW_HTML-->',(root/'ui/review.html').read_text(encoding='utf8'))
html = html.replace('/*AI*/','\n'.join((root/'ui'/file).read_text(encoding='utf8') for file in ['ai.js','workflow.js','trial.js','review.js','engine.js','studio.js']))
html = html.replace('/*DATA*/',json.dumps(data, ensure_ascii=False).replace('<',r'\u003c'))
html=html.replace("<!--LAB-->",(root/"ui/lab.html").read_text(encoding="utf8"))
html=html.replace("/*LAB_JS*/","\n".join((root/"ui"/name).read_text(encoding="utf8") for name in ["checks.js","lab.js"]))
license_text=(root/'ui/vendor/ACORN-LICENSE.txt').read_text(encoding='utf8')
parser=(root/'ui/vendor/acorn.js').read_text(encoding='utf8')
assert '</script' not in parser.lower()
html=html.replace('/*PARSER*/','/* Acorn 8.15.0\n'+license_text+'*/\n'+parser)
(root/'OpenMaintainer.html').write_text(html,encoding='utf8')

(root/'openmaintainer/OpenMaintainer.html').write_bytes((root/'OpenMaintainer.html').read_bytes())
