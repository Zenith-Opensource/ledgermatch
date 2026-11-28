# Approach

## Problem understood
LedgerMatch helps a finance reviewer compare payment notifications with settlement payouts. It must avoid counting duplicate notifications twice, classify refunds correctly, and match settlement references even when their formatting differs.

## Codebase map
- `index.html` contains the browser form.
- `app.py` receives the submitted form in `Handler.do_POST()`, parses the rows in `render()`, and displays result tables.
- `product.py` parses the input and calls the payment workflows. `evaluate_with_audit()` adds the audit history to the results and saves a summary after a form submission.
- `workflows.py` contains `net()`, `state()`, and `match()`.
- The test files check the workflow rules.

## Implementation and reasoning
- `net()` counts each event ID once. Different event IDs still count separately, even when their amounts are equal.
- `state()` compares the refund with the capture and returns `captured`, `partial`, `refunded`, or `invalid`.
- `match()` normalizes references by ignoring case, hyphens, and outer spaces, then totals all matching settlement rows.
- The audit trail saves the UTC time and summary counts for a successful run in `audit_log.txt`. The app displays the ten most recent runs.

## Verification
I ran `py -3 -m unittest discover -v`. The terminal screenshot showed 300 tests run and `OK`.

The sample scenario should show A matched at 1,000 paise and B short by 100 paise. The screenshot also showed `audit_log.txt` in the project folder.