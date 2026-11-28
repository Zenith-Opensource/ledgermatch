# Optimizations

## Implemented

### Correctness and reliability

The existing `net()` fix counts the first occurrence of each event ID using a set. It takes average O(n) time and O(u) extra memory for n events and u unique IDs. This prevents duplicated payment and refund notifications from changing the balance while preserving distinct events with equal amounts.

`state()` uses explicit comparisons to separate invalid, captured, partial and fully refunded amounts. Its time and space are O(1).

`match()` normalizes references and sums matching settlements in one scan, retaining a separate presence flag. This preserves distinct equal-value lines and distinguishes missing records from present zero totals. One match takes O(s) time for s settlement rows, excluding reference-string length, and constant accumulator space.

### Maintainability and presentation

`product.py` now imports the shared `normalized()` helper from `workflows.py`; matching rules have one implementation. The product translates `excess` to the required `excess payout` label without changing the workflow contract or signed difference. Integer paise are retained throughout.

### Verified improvement

The same 300 supplied tests fail 244 times on reconstructed starter commit `0fc2a4f` and pass completely on the corrected workflows. The full current run passes 318 tests, including eight workflow and ten application regressions. `demo.py` processes all 6,000 supplied records. These are correctness and regression results, not performance benchmarks. No measured speed or memory improvement is claimed.

## Considered but not implemented

A lookup keyed by normalized reference could reduce repeated settlement scans for many payments. The current product loops over the data per payment and can take O(p(e+s)) work for p payment references, e events and s settlement rows, excluding string costs. A lookup would consume extra memory and require separate verification. Inputs are capped at 200 rows per textarea, so this continuation keeps the existing behavior and focused scope.

Sorting exceptions by discrepancy could help prioritization, but it would add an original feature and change the existing order. Smart Exception Triage and an Investigation Dashboard are deferred at the user's request. No feature sorting or feature-specific tests were added.

## Future improvements

Complete one original feature only after defining the reviewer's need and success criteria. Add a normal and edge-case browser demonstration and regression tests, then update the submission evidence. If larger datasets become a requirement, measure the existing aggregation and a normalized lookup against the same records before choosing a performance change.
