# Approach

## Problem understood
LedgerMatch must deduplicate payment events by event ID, classify cumulative refunds, and reconcile settlement rows using normalized payment references.

## Codebase map
`app.py` renders the browser form and validates its CSV inputs; `product.py` parses those inputs and assembles reports; `workflows.py` contains the calculations. The contract, extended and scale test modules check workflow behavior.

## Plan
Correct the three calculation functions in `workflows.py`, preserving the existing public function signatures. Add regression tests for boundaries and normalized references. Add an optional browser input for investigation notes, displayed as a separate report without changing calculations.

## Implementation summary
- `net`: count only the first occurrence of each event ID.
- `state`: classify zero, partial, full, negative and excessive cumulative refunds; nonpositive capture is invalid.
- `match`: normalize references (trim whitespace, remove hyphens and case-fold), aggregate matching settlement rows, then classify missing/matched/short/excess.
- Original feature: optional reviewer notes keyed by payment reference in the browser report.

## Verification
`python -m unittest discover -v` completed successfully: 306 tests passed. The `demo.py` output is a sample data-processing counter, not a reconciliation correctness report. Browser note entry should be manually verified by launching `python app.py` and submitting the example input with an optional note.
