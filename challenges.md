# Challenges

## 1. Event identity and keeping the baseline clean

Equal amounts can come from different events. The regression uses two
separate 15-paise refunds and repeats only one ID. The starter returned
55 paise. The fixed result is 70. An empty event list still returns zero.

The evaluation checkout already had a working set-based draft and a refund
parameter rename. Baseline checks used a separate worktree at `main` so
they ran against the original code. The first commit carries forward the
event draft and preserves the starter refund signature for the next issue.

## 2. Refund boundary cases

The single check treated a negative refund as true. The new test uses a
capture of 2 and tries -1, 0, 1, 2 and 3. Before the change, three of those
checks failed. After the change all five passed. A second test checks
that callers can still use the original `capture` keyword. Refund review
classifies an amount independently of the payment balance.

## 3. Match totals, including zero

The starter could display the right settled number while its separate
status check said missing. For a zero total, the code also needs to know
whether a matching row was present. A simple `found` flag records that
fact. Regression tests cover equal-value payouts, reference formats,
excess after an exact row, zero vs. absent, and the browser follow-up list.

## 4. Compare payment differences of either sign

Sorting by the signed difference would put a large excess below a small
shortage. We sort by size and still display the original sign. Equal
sizes keep the original order. The amount filter also treats zero as a
real search value. Tests cover ties, a zero amount, combined filters,
an empty result, and clearing filters after editing the input. A missing
field now leaves the other boxes available to fix instead of losing the row.
