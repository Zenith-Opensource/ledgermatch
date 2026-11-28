# Optimizations

## Implemented

`net()` uses a set of event IDs to count first occurrences. This takes average O(n) time and O(u) extra memory for n events and u unique IDs. Distinct events with equal amounts still count. `state()` uses explicit comparisons in O(1) time and space.

`match()` normalizes references and sums matching settlements in one scan, retaining a presence flag. One call takes O(s) time for s settlement rows, excluding string length, with constant accumulator space. Sharing `normalized()` between workflows and the product avoids inconsistent matching rules.

Smart Exception Triage sorts k exceptions by absolute difference in O(k log k) time. Stable ties preserve input order. All payments remains in input order, while signed amounts remain available for interpretation. The investigation explanation reads an existing computed payment row instead of recalculating financial results.

The interface makes totals, statuses and investigation details easier to scan while retaining integer paise and the existing input validation. Displaying `excess payout` clarifies negative differences without changing the workflow API.

Correctness is verified against the same 300 supplied tests: the reconstructed starter has 244 failures and the corrected workflows pass all 300. The offline demo processes all 6,000 records. Current feature and regression results are recorded in [approach.md](approach.md). No measured speed or memory improvement is claimed; test runtimes are not benchmarks.

## Considered but not implemented

A lookup keyed by normalized reference could reduce repeated scans for many payments. The current product can take O(p(e+s)) work for p payment references, e events and s settlement rows, excluding string costs. A lookup adds memory and more bookkeeping; the current inputs are limited to 200 rows per section. The simpler implementation remains easier to explain and verify for this evaluation.

Persistent investigation notes, database storage and deployment were not needed for these features. The dashboard explains the current submitted data; it does not create a permanent case history.

## Future improvements

If larger datasets become a requirement, benchmark the existing aggregation and a normalized lookup on the same inputs before changing the design. If reviewers need to share investigations over time, define note ownership and persistence before adding storage. Keep regression coverage and reproducible browser examples alongside any future changes.
