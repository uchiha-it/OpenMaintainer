# OpenMaintainer | Offline review walkthrough

Choose **Issue triage** in the navigation bar first.

## Reviewer walkthrough

Open OpenMaintainer.html in a modern browser, select English and choose **Take a tour**. No installation, sign-in or live API is required.

1. Start with six synthetic reports across two languages. The dashboard flags one incomplete bug and one unclassified issue.
2. Choose **Find gaps**. Row 2 describes the expected download, but the actual behavior is a placeholder. A useful follow-up is “After you click Export, does the page show an error, stay busy or produce an empty file?”
3. Choose **Simulate reply**. The synthetic reporter says the button remains stuck. Missing details drop from one to zero. No one has confirmed the underlying defect.
4. Choose **Review unknown**. The title “More context” lacks enough information. A maintainer must decide what to ask next.
5. Finish and export the full JSON summary. It includes row positions and counts. It omits free text, author names and original issue numbers. Reset to restore the original queue.

## Local AI demo for a maintainer review

Select Try local AI after choosing English. Compare the rules-only and assisted views. The first report describes an application freezing when Print is clicked. Accept the proposed bug category locally, inspect its checklist and undo the decision. Compare the English feature request and the French guide update with the vague fourth title. This demonstrates a review workflow, including when the model stays silent.
