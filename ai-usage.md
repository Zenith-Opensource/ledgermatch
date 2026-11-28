# AI Tool Use

AI tool used: ChatGPT.

## How it assisted

I used ChatGPT as a learning and development assistant during the LedgerMatch evaluation work.

I asked for help with:

- Understanding the repository structure and data flow.
- Understanding the three assigned workflow problems.
- Reviewing Python logic for duplicate events, refund states and settlement matching.
- Understanding Git commands for staging, committing and pushing changes.
- Planning the Payment Follow-up Notes feature.
- Understanding how to handle optional browser form inputs.
- Identifying validation cases for unknown payment references and duplicate notes.
- Preparing documentation based on the implemented work.

## What I accepted or changed

I reviewed the suggested implementation and applied the changes in my repository.

The final implementation uses:

- A set to track duplicate event IDs.
- Conditional checks for refund classification.
- Normalized references and accumulated settlement amounts.
- A dictionary to associate follow-up notes with normalized payment references.
- Optional notes input with validation for unknown payment references and duplicate notes.

I also added regression tests for the original workflow fixes and the new Payment Follow-up Notes feature.

## Verification and responsibility

I ran Python commands and tests locally to verify the implementation.

I also:

- Ran the supplied test suite and additional regression tests.
- Executed `python3 demo.py` to check the three workflows.
- Tested the Payment Follow-up Notes feature with normal and invalid inputs.
- Checked the browser application and its handling of optional notes.

The demo successfully processed 2,000 records for each of the three workflows.

The final combined automated test count and result should be recorded after running the complete test suite again.

I am responsible for understanding, explaining and defending the submitted code during evaluation.
