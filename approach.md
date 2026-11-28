# Approach

## Problem understood
LedgerMatch had issues with duplicate payment events, refund classification and settlement reconciliation. The goal was to make payment and settlement processing accurate and reliable.

## Codebase map
workflows.py: Contains the core functions net(), state() and match().
product.py: Uses the workflow functions.

## Plan
I first ran the existing tests to identify failures. Then I inspected the affected functions and fixed them one by one.

## Implementation summary
Updated net() to ignore duplicate event IDs.
Updated state() to correctly classify full, partial and invalid refunds.
Updated match() to normalize references and sum matching settlement rows.
Made a function, "normalize" in workflows.py to fix case sensitivity for matching ID.

## Verification
Ran python -m unittest -v.
Initially, 244 out of 300 tests failed.
Now, All 300 tests passed successfully.
Final result: OK.
