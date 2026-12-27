# OpenMaintainer 0.6 | Offline workflow

Choose **Issue triage** in the navigation bar first.

## Reviewer walkthrough

Open the HTML file offline. Select **Workflow demo**. Eight synthetic reports exercise the two languages. The dashboard counts the entire queue, including rows outside the active filter. Priority sorting preserves the original row numbers. Select row 1, compare it with 5, then dismiss or restore the candidate. No tickets are merged. Try a draft and inspect which questions it asks. Changing language replaces the temporary draft. Closing discards it.

The interface offers transparent review ordering. A short list of multilingual title phrases about outages or data loss takes precedence, followed by possible bugs, unclassified reports and other work. Substring matches can miss synonyms or match negations. Verify the actual impact. Drafts are templates selected by category and missing fields. Neither priority nor wording uses generative AI.

## Evidence and limitations

The browser compares up to 250 titles locally. For each pair it uses the first 320 Unicode characters of each title, lowercases and normalizes marks, and compares sets of words and within-word trigrams. A five-nearest-neighbor classifier uses 21 synthetic labeled pairs in ml/pairs.json. It uses token Dice similarity, trigram Dice similarity and the word count ratio. Matching requires four positive neighbors and both similarities at least 0.60. Exact normalized matches of length eight or more bypass the model. Otherwise titles must have at least three distinct words each. Sorting by priority and hiding matches only changes this session. The model does not reason about translations or underlying causes.

On 12 separate synthetic pairs in ml/pair-evaluation.json the system surfaced 5 of 6 labeled matches and none of 6 unrelated pairs. It missed one paraphrase. The test is illustrative and its scope is too small for conclusions about real repositories. No real-world savings or adoption have been measured.

The optional trial randomizes the order of two four-title sets and the order of manual and assisted rounds independently. Each round contains a bug, feature, documentation item and ambiguous title. Both modes require a human answer. A monotonic clock measures from Start through the fourth answer. Switching away during a round requires restarting it. The session displays seconds and correct answers, then discards them on close. It measures title classification only. Repetition, familiarity, order and item difficulty may influence results. Before any future external study, obtain explicit permission to collect or report results separately. Participation here never authorizes sharing.

## Reproduction

Run python ui/build.py and python -m unittest discover -s tests. The optional ui/verify.py uses Playwright with Chromium and checks browser behavior, including the consent gate, both timing rounds, queue sizes, privacy, and the synthetic pairs. Set CHROMIUM to a local browser executable if required. Automated clicks only verify the interface. Do not report those timings as human results.
