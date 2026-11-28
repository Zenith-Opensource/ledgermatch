# Challenges

## Distinguishing two kinds of duplicate

Payment notifications are deduplicated by event ID, while separate settlement lines must all count even when their amounts match. For example, two events with different IDs and amounts of 500 must total 1,000, and two distinct 500-paise settlement lines must both count. The existing `net()` fix uses a set of IDs; `match()` sums all matching rows. Regression tests now protect both rules, including repeated negative refund events.

## Distinguishing missing settlement from a zero total

A zero settlement total can come from a real row. It does not prove that no settlement exists. The existing `match()` fix tracks presence separately from the sum. A present zero-value row against expected zero is `matched`; no matching row is `missing`. The workflow and application tests verify these boundaries, and a present zero settlement against expected 1,000 remains `short`.

## Correcting presentation without changing the workflow contract

The Student Guide requires the interface to label a negative difference `excess payout`, while supplied workflow tests expect `match()` to return `excess`. Changing the workflow status would break that contract. The correction translates the label in `product.evaluate()` and retains the numeric difference, such as expected 1,000 minus settled 1,100 = -100. Added tests check the product result, rendered table and HTTP response.

## Checking the real application API

Earlier suggested tests were based on assumptions about input shapes. Inspection showed that `evaluate()` takes lists of CSV columns, while `render()` takes textarea strings and applies additional validation. In particular, an empty settlement textarea is an error; a missing payment settlement is tested using another valid settlement row. The added tests use the actual APIs and validate real row limits, column counts, integer amounts, unique line IDs and positive captures. Feature-priority tests from the earlier proposal were excluded because the feature is deferred.

## Reconciling documentation with the working tree

The starting documents claimed shared normalization, but `product.py` still defined a duplicate helper. They also described added regressions as pending even though the local untracked file already contained eight tests. The continuation preserves those tests, removes the duplicate normalization implementation, and updates the documents against verified results. Older reports of intermediate test counts or authentication troubleshooting are not used as fresh evidence.

The reproduced starter baseline is 56 passed and 244 failed; the verified full suite now passes 318 tests. Supplied tests and data remain unchanged. Recording the baseline separately from current results makes the improvement reproducible without inventing execution history.

## Outstanding work

No feature work was attempted during this continuation. One original feature, its regression tests and its normal/edge browser demonstration are still required. Smart Exception Triage and the Investigation Dashboard remain deferred. The final submission must wait for that work and the user's review of the complete contribution.
