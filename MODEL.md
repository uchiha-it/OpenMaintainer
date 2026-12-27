# Local title classifier | Model card

## Scope

This experimental assistant suggests one of three categories for issue titles that the existing rules leave unclassified. It supports French and English. It cannot investigate causes, validate a report or fix code. The classifier runs in the browser or in Python using the same bundled weights. No account or API key is required.

## Data and training

The development corpus contains 60 authored synthetic titles, ten per language per class. No imported reports are training examples. The model uses binary word presence, smooth inverse document frequency, L2 normalization and multinomial logistic regression. It uses the first 512 characters of the title. Only known words contribute to the score. The model declines to suggest a class with fewer than two distinct known words, a top softmax score below 0.62 or a lead below 0.24 over the next class. Scores have not been calibrated as probabilities of correctness.

To rebuild the weights in a separate training environment with scikit-learn 1.8.0 installed, run `python ml/train.py` then `python ui/build.py`. The regular CLI, evaluation and browser app need no scikit-learn installation. Review corpus changes and run tests before distributing a changed model.

## Reproducible evaluation

Run `python ml/evaluate.py`. All 24 titles in ml/evaluation.txt were unclassified by the rules. The evaluation uses 12 titles per language, including three deliberately vague titles each. These titles are separate from the training set but share vocabulary and come from the same development process.

| Outcome | Count |
| --- | ---: |
| Suggestion matched expected category | 16 |
| Incorrect suggestion | 0 |
| No suggestion | 8 |
| Total | 24 |

All six deliberately vague titles and two actionable titles received no suggestion. These synthetic results do not measure real-world performance.

## Review and privacy

Before accepting a suggestion, check the underlying text. The model ignores word order and can misinterpret negation, ambiguous wording and unfamiliar project names. The CLI only lists suggestions. Browser decisions affect the temporary summary and can be undone. Editing a row clears its decision. Disabling AI pauses existing decisions and hides them from export until re-enabled. Resetting the queue discards them. Exports can reveal row positions and decisions. Keep them private when appropriate.

## Related titles

The browser now also includes a distinct nearest-neighbor model for title similarity. The feature definitions, thresholds, synthetic pair test and limitations are documented in [WORKFLOW.md](WORKFLOW.md). The category classifier described above remains unchanged.

## Project assistant and generation

The browser uses three supervised nearest-example classifiers. They compare normalized word and character trigram features with inverse document frequency weights using cosine similarity. They retrieve an assistant topic, an inferred function role and a release category respectively. The training examples are in ml/assistant.json. Scores below 0.27 or with a lead below 0.035 produce an unknown result. Questions are classified independently. The conversation shows recent questions and answers, without learning from them.

Responses use computed metrics and fixed messages. A function role can trigger a refactoring suggestion, input candidates for a one-parameter function, and a documentation hint. Expected outputs must be documented or entered by a person. Structural flags, Markdown formatting, explicit commit prefixes and test code emission follow deterministic rules. This implementation has no cloud model or free-form LLM. Names are imperfect signals. The model can misunderstand intent and suggest inappropriate examples. Inspect the generated artifacts. See VALIDATION.md for tests.
