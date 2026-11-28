# Approach

LedgerMatch helps a reviewer find payments whose expected and settled
amounts differ. The browser sends the values from each input box to `app.py`.
`product.py` prepares the inputs and calls `workflows.py`. The offline
demo reads the sample dataset and calls the same calculations.

The unchanged `main` checkout at `0fc2a4f` ran on Windows with Python 3.14.4.
The demo processed 2,000 records per workflow. Discovery found 56 passes and
244 assertion failures across 300 supplied tests.

## 1. Prevent duplicate postings

`net()` added every delivery. A repeated payment or refund therefore changed
the expected total twice. The existing local draft used a set of event IDs.
The fix keeps that loop and adds an amount only on the first sight of its ID.
Different IDs may still carry equal signed amounts.

With the default browser inputs, A's expected amount changed from 2,000 to
1,000 paise. A's status still said `missing` at this stage because settlement
matching was pending. The supplied `test_net_01` changed from failing
(2,000 versus 1,000) to passing. Both new tests passed. Discovery found
143 passes and 159 failures (302 tests total). The remaining failures
belonged to refund classification and settlement matching.

Reproduce with `py -3 app.py`, `py -3 -m unittest -v -k test_net` and
`py -3 -m unittest discover -v`. See [issue 1 evidence](evidence/01-event-postings/).

## 2. Classify refunds and reversals

`state()` used a true-or-false check. It called every nonzero refund
`refunded`, including partial, negative and excessive values. The fix
checks the amount against the original positive capture. Out-of-range
refunds are invalid, zero is captured, an equal refund is refunded, and
an amount between the two is partial.

With a capture of 1,000 paise, the browser now labels 200 as partial,
-1 and 1,001 as invalid, zero as captured, and 1,000 as refunded.
The supplied partial, negative and excessive tests and the two new
refund tests passed. Discovery found 220 passes and 84 settlement
failures (304 tests total).

Reproduce with `py -3 -m unittest -v -k test_state` and
`py -3 -m unittest discover -v`. See [issue 2 evidence](evidence/02-refund-states/).

## 3. Reconcile settlement rows

`match()` checked for one exact reference and amount pair. It missed
split payouts and treated short and excess payouts as missing. One shared
normalizer now removes hyphens and surrounding whitespace and ignores
letter case. The matcher adds every matching row and keeps a separate
flag for whether a row exists. A zero-value row and no row can therefore
produce different statuses. The browser spells out `excess payout`
and keeps the signed difference.

With the default browser inputs, A matches and stays in All payments.
Only B needs follow-up, short by 100 paise. At 1,000 paise paid out,
the follow-up list is empty. At 1,100, B shows a difference of -100 and
the excess label. With the same split and differently formatted rows
used in the screenshots, A is matched and B is marked excess.
The targeted run passed 15 tests. Discovery after the three fixes passed all 312
tests (300 supplied, 12 new), and the demo processed all 6,000 records.

Reproduce with `py -3 app.py`, `py -3 demo.py` and
`py -3 -m unittest discover -v`. On macOS or Linux use `python3`.
See [issue 3 evidence](evidence/03-settlement-matching/).
## 4. Smart Exception Triage and payment filters

The reviewer can see the largest payment differences first or find a
specific payment. The HTML form sends optional filters. `app.py` keeps
the selected values and reads the amount as a whole number. `product.py`
filters the payment rows and sorts the follow-up list by the size of the
difference. The All payments table keeps the original payment order.

The [README demo](README.md#try-both-features) showed C102, C103, then B.
The combined filters found only C102. An unknown reference showed no
payments, and clearing filters brought back the same entered rows.
The input sections use one box per value. The browser sends the fields in
row order, and `render()` rebuilds the rows before calling `evaluate()`.
The input tests cover a negative event amount and an incomplete row.
Nine review and input tests passed. Full discovery passed 321 tests.
