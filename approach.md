# Approach

## Problem understood
The goal was to check payment and settlement records correctly. The system should handle duplicates, refunds, and payment mismatches.

## Codebase map
<!-- List the files or modules you inspected and explain how data moves through the application. -->
workflows.py: Main fixes were made here.
products.py: A few small changes were made.
Other Python files: Inspected to understand the application flow.
The data is validated, processed, and converted into final payment reports.

## Plan
<!-- Describe the implementation steps and why you chose them. Include important alternatives you considered. -->
I worked on smaller functions first.
Handle duplicate events.
Check refund status.
Match settlement records.
Combine everything in the main workflow.

## Implementation summary
<!-- Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together. -->
Modifieed net() to handle duplicate transaction notifications/events.
Modified state() to check for refunds and give each a status.
Modified match() to match settlement records and give each a status.
All of these changes were done in workflows.py

## Verification
<!-- List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful. -->
Logic was tested using sample inputs and manual checks. I have not run the unit tests given yet. The changes are local, they have not been pushed to Github yet.