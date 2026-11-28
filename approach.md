# Approach
# Approach

## Problem understood

LedgerMatch helps a finance reviewer compare payment notifications with settlement payouts. The workflow rules must prevent a repeated notification from inflating the expected total, classify refunds against the original capture, and match settlement references even when their capitalization, hyphens, or outer spaces differ.

## Codebase map

- `app.py` reads the browser form, parses its CSV rows, calls `product.evaluate()`, and renders the returned tables.
- `product.py` parses and validates the three input groups, normalizes payment references, calls the workflow functions, and builds the follow-up, all-payments, and refund-review tables.
- `workflows.py` contains `net()`, `state()`, and `match()`, which implement the three payment rules.
- `index.html` provides the page structure; `style.css` styles the form and result tables.
- `test_contract.py`, `test_extended_contract.py`, and `test_scale_contract.py` check the workflow contracts and edge cases. `demo.py` reads the offline JSONL examples.

For the browser flow, form data goes through `app.py` to `product.evaluate()`, which parses and validates it, calls `workflows.py`, and returns tables for `app.py` to display.

## Plan

I followed the three issue briefs and kept the changes focused on the existing workflow rules. Event IDs identify duplicate notifications, while separate settlement rows remain separate even when their amounts are equal. Refund state is determined by comparing the cumulative refund with the capture. Settlement references are normalized before comparison, and a separate “found” flag distinguishes no matching row from a matching zero-value row.

## Implementation summary

- **Prevent duplicate postings (`net`)**: keep a set of event IDs and add the signed amount only for the first occurrence of each ID.
- **Classify refunds (`state`)**: return `invalid` for a non-positive capture or a refund below zero or above the capture; otherwise return `captured`, `partial`, or `refunded` according to the refund amount.
- **Reconcile settlements (`match`)**: compare references after removing hyphens and outer whitespace and ignoring letter case; sum every matching row; return `missing`, `matched`, `short`, or `excess`.
- **Product output (`product.evaluate`)**: use the workflow results to show follow-up exceptions, all payment balances, and refund states.

This note describes the workflow fixes visible in the current code. It does not claim that an additional original feature has been implemented.

## Verification

The test commands have not been run as part of preparing this note. Run these from the repository root and replace this sentence with the actual results before submitting:

```powershell
py -3 -m unittest discover -v
py -3 demo.py
```

The browser app can be started with `py -3 app.py`; check the sample scenario in the browser and record the observed results separately.
