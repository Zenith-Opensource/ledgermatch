# Approach

## Summary
- Fixed the core reconciliation workflows in `workflows.py` so duplicate event IDs are deduplicated, refund states are classified accurately against the captured amount, and settlement references are normalized before summing and comparing against expected amounts.
- Added follow-up notes parsing and validation in `product.py` (`parse_notes`, `MAX_NOTE = 200`) so finance reviewers can attach notes to payments and view them in exceptions and all-payments tables.
- Added automated regression coverage for the follow-up notes feature and verified results via the `unittest` suite and local browser review (`http://127.0.0.1:8765`).

## Affected Functions & Files
- `workflows.py`: Updated the net calculation, refund state classification, and settlement reconciliation logic to satisfy the workflow contracts and boundary rules.
- `product.py`: Added follow-up notes parsing (`partition(',')`), normalized reference matching (`normalized(ref)`), `known_refs` validation, empty/length (`MAX_NOTE`) checks, and multiple-note joining.
- Regression test file: Added unit tests covering normal note parsing, commas inside note text, multiple notes on the same payment reference, empty notes, unknown references, and exceeding `MAX_NOTE`.

## Alternatives Considered
- Splitting notes on every comma instead of using `partition(',')`: Rejected because valid follow-up notes can contain commas (such as `Asked bank on Monday, waiting for reply`), and splitting on all commas would drop text after the first comma.
- Silently ignoring unknown payment references or empty notes: Rejected because raising clear `ValueError` messages helps a reviewer catch typos or blank notes immediately.

## Verification Evidence
- Baseline test run: `300` starter tests (`56` pass, `244` fail).
- Post-fix verification: Ran the `unittest` suite and verified all tests pass, plus checked the Payment A vs. Payment B scenario and follow-up note updates in the browser app.
-