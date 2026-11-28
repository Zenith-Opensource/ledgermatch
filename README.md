# LedgerMatch

A merchant receives two copies of a capture notification, a partial refund and a settlement with a differently formatted reference. Show the finance team which balances agree and which records need investigation.

## Start the browser app

Run `python3 app.py` from the repository root using Python 3.9 or newer (Windows: `py -3 app.py`). Open http://127.0.0.1:8765. See [STUDENT-START.md](STUDENT-START.md) for the full setup.

## Issue 1 · Prevent duplicate postings

Each tuple contains an event ID and signed integer paise. Return the sum of first occurrences. A repeated ID always has the same payload. Negative entries represent refunds.

## Issue 2 · Classify refunds and reversals

Given a positive capture and cumulative refund in paise, return captured, partial, refunded or invalid for negative or excessive refunds. A full reversal uses the full refunded amount.

## Issue 3 · Reconcile settlement records

For one merchant and currency, match the reference ignoring case, hyphens and outer whitespace. Sum distinct settlement rows supplied for that reference. Return missing, matched, short or excess. Inputs already have unique row IDs upstream.

## Enter payment data

Payment notifications, settlement lines, and refund review each have
three labeled input boxes per row. Use **Add row** for another entry or
**×** to remove one. Enter all amounts as whole paise, including a minus
sign for a signed payment event that reduces the balance.

## Review payments

**Smart Exception Triage** shows the biggest differences at the top of
Follow-up exceptions. A shortage of 300 paise and an excess of 300 paise
have the same priority.

**Payment filters** let you search by part of a reference, choose a status,
or enter an exact amount in paise. An amount can match the expected amount,
the settled amount, or the signed difference. Click **Apply filters**.
**Clear filters** brings back all payments and keeps your input rows.

### Try both features

Start with the default example. Click **Add row** twice under **Payment
notifications** and fill the three boxes with `C-102, C-01, 1000` and
`C-103, D-01, 300`. Add a row under **Settlement lines** and fill its
three boxes with `S-04, C-102, 1300`. Click **Run example**.
Follow-up shows C102 (-300), C103 (+300), and B (+100), in that order.

Search for `c-10`, select **Excess payout**, and enter `-300` as the
amount. Only C102 appears. Change the reference to `xyz` to see the
empty result. Then clear the filters to show all four payments again.

Run `python3 -m unittest discover -v` (Windows: `py -3 -m unittest discover -v`).
The full suite passes 321 tests, including 9 for the review and input controls.
See the [browser screenshots](evidence/04-review-features/) for both features.

## Your contribution

Fix the three workflows and build one original feature using HTML/CSS and Python. Keep the supplied tests intact and add regression tests. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [issue briefs](ISSUES.md).
