"""Offline development-only training. Never reads imported reports."""
import json
import re
import unicodedata
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

root = Path(__file__).resolve().parents[1]
texts, labels = [], []
for line in (root / 'ml/training.txt').read_text(encoding='utf8').splitlines():
    if line.startswith('['):
        label = line[1:-1]
    elif line:
        texts.append(''.join(c for c in unicodedata.normalize('NFD',line.lower())
                             if unicodedata.category(c) != 'Mn'))
        labels.append(label)
vectorizer = TfidfVectorizer(token_pattern=r'[^\W_]{2,}', binary=True)
features = vectorizer.fit_transform(texts)
clf = LogisticRegression(C=12, max_iter=500, tol=1e-7).fit(features, labels)
model = dict(labels=clf.classes_.tolist(), bias=clf.intercept_.round(7).tolist(),
             weights={word:[round(float(vectorizer.idf_[i]),7),*clf.coef_[:,i].round(7).tolist()]
                      for i,word in enumerate(vectorizer.get_feature_names_out())},
             minScore=0.62, minMargin=0.24, minWords=2)
(root/'openmaintainer/model.json').write_text(json.dumps(model,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
