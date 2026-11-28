# Assigned issues

# Prevent duplicate postings

A merchant receives two copies of a capture notification, a partial refund and a settlement with a differently formatted reference. Show the finance team which balances agree and which records need investigation.

Expected behavior: Each tuple contains an event ID and signed integer paise. Return the sum of first occurrences. A repeated ID always has the same payload. Negative entries represent refunds.

Reproduce with python3 -m unittest -v from the track directory. Inspect the failing net examples and trace one input through demo.py. Add one fresh boundary regression and demonstrate the corrected output.


# Classify refunds and reversals

A merchant receives two copies of a capture notification, a partial refund and a settlement with a differently formatted reference. Show the finance team which balances agree and which records need investigation.

Expected behavior: Given a positive capture and cumulative refund in paise, return captured, partial, refunded or invalid for negative or excessive refunds. A full reversal uses the full refunded amount.

Reproduce with python3 -m unittest -v from the track directory. Inspect the failing state examples and trace one input through demo.py. Add one fresh boundary regression and demonstrate the corrected output.


# Reconcile settlement records

A merchant receives two copies of a capture notification, a partial refund and a settlement with a differently formatted reference. Show the finance team which balances agree and which records need investigation.

Expected behavior: For one merchant and currency, match the reference ignoring case, hyphens and outer whitespace. Sum distinct settlement rows supplied for that reference. Return missing, matched, short or excess. Inputs already have unique row IDs upstream.

Reproduce with python3 -m unittest -v from the track directory. Inspect the failing match examples and trace one input through demo.py. Add one fresh boundary regression and demonstrate the corrected output.

## Browser acceptance and original feature

Show net payments, refund states and settlement exceptions with expected and actual totals. Verify the workflow with the browser starter and add one original feature. Record a normal case and an edge case with expected and observed results.

## Implementation notes

### 1. Prevent duplicate postings

A repeated event ID previously raised A's expected amount to 2,000 paise.
Tracking seen IDs gives the correct 1,000. The targeted run passed 3 tests.
[Browser and test evidence](evidence/01-event-postings/).

### 2. Classify refunds and reversals

A refund of 200 against a capture of 1,000 now shows partial. Negative
and excessive refunds show invalid. Five targeted tests passed.
[Browser and test evidence](evidence/02-refund-states/).

### 3. Reconcile settlement records

The matcher now adds all rows for the normalized reference and reports
missing, matched, short or excess. With the default browser input, A
matches and only B is short. Discovery after the three fixes passed 312 tests.
[Browser and test evidence](evidence/03-settlement-matching/).

## Added review features

Smart Exception Triage orders Follow-up exceptions by the size of the
payment difference. Payment filters combine reference, status, and exact
amount matches. The browser demo confirmed that C102 and C103 tie at
300 paise and stay ahead of B at 100 paise. Running the three filters
together finds C102, and an unknown reference shows an empty result.
Each payment, settlement, and refund row has its own field boxes and
controls to add or remove a row. The [README](README.md#try-both-features)
has the sample inputs.
