"""Title-only suggestions with an offline linear model and explicit abstention."""
from functools import lru_cache
import json
from math import exp, sqrt
from pathlib import Path
import re

from .sections import normalize


@lru_cache(maxsize=1)
def _model():
    return json.loads(Path(__file__).with_name('model.json').read_text(encoding='utf8'))


def suggest(title: str) -> str | None:
    model = _model()
    words = sorted(set(re.findall(r'[^\W_]{2,}', normalize(title[:512]))))
    features = [model['weights'][w] for w in words if w in model['weights']]
    if len(features) < model['minWords']:
        return None
    length = sqrt(sum(f[0]**2 for f in features))
    logits = [bias + sum(f[0]*f[i+1] for f in features)/length
              for i,bias in enumerate(model['bias'])]
    scores = [exp(x-max(logits)) for x in logits]
    ranked = sorted(range(len(scores)), key=scores.__getitem__, reverse=True)
    first, second = ranked[:2]
    total = sum(scores)
    if (scores[first]/total < model['minScore'] or
            (scores[first]-scores[second])/total < model['minMargin']):
        return None
    return model['labels'][first]
