# Optimizations

## Implemented

### Reliability: accurate bucket classification across all three workflows

Fixing duplicate-event filtering, four-way refund state branching, and reference normalization ensures every input lands in the exact status bucket specified by the contract (`missing`, `matched`, `short`, or `excess` for settlements; `captured`, `partial`, `refunded`, or `invalid` for refunds).

- **Before (`python3 demo.py` on starter `workflows.py`):**

  ```text
  {'operation': 'net', 'inputs': [[['c', 1000], ['r', 0]]]} => 1000
  {'operation': 'net', 'inputs': [[['c', 1001], ['c', 1001], ['r', -1], ['r', -1]]]} => 2000
  {'operation': 'state', 'inputs': [100, 0]} => captured
  {'operation': 'state', 'inputs': [101, 2]} => refunded
  {'operation': 'match', 'inputs': ['PAY-0', 100, []]} => missing
  {'operation': 'match', 'inputs': ['PAY-1', 101, [['pay1', 40], ['PAY-1', 61]]]} => missing
  Processed: {'net': 2000, 'state': 2000, 'match': 2000}
  ```

- **After (`python3 demo.py` on updated `workflows.py`):**

  ```text
  {'operation': 'net', 'inputs': [[['c', 1000], ['r', 0]]]} => 1000
  {'operation': 'net', 'inputs': [[['c', 1001], ['c', 1001], ['r', -1], ['r', -1]]]} => 1000
  {'operation': 'state', 'inputs': [100, 0]} => captured
  {'operation': 'state', 'inputs': [101, 2]} => partial
  {'operation': 'match', 'inputs': ['PAY-0', 100, []]} => missing
  {'operation': 'match', 'inputs': ['PAY-1', 101, [['pay1', 40], ['PAY-1', 61]]]} => matched
  Processed: {'net': 2000, 'state': 2000, 'match': 2000}
  ```

- **Verification:** Confirmed across all 300 supplied tests plus 7 feature tests (`python3 -m unittest discover`, `Ran 307 tests in 0.003s`, `OK`) and all 6,000 rows in `demo.py`.

### Usability and single-pass aggregation: Total outstanding (`totals.py` & `product.py`)

- Added `Total outstanding` (`Total short (paise)` and `Total excess (paise)`) directly above `Follow-up exceptions` so finance reviewers immediately see total exposure without manually summing rows.
- `summarize_gaps(gaps)` computes both totals in a single $O(k)$ pass over the exception gaps without allocating separate positive/negative lists, and `product.py` reuses the already-computed `expected - settled` gap (`r[3]`).

### Lookup efficiency and clarity in `workflows.py`

- **`set` deduplication in `net()`:** Using a `set` (`seen`) gives O(1) average-case membership checks per event instead of scanning a list of seen IDs.
- **Shared normalization helper `norm(ref)`:** Extracted reference normalization (`str(ref).strip().lower().replace("-", "")`) into `norm(ref)` so both the target reference and every settlement row follow the exact same rule without duplicated string transformations.

## Considered but not implemented

- **Pre-indexed settlement lookup in `match()`:** `match(ref, expected, rows)` scans all `rows` on every call ($O(n)$ per call). Building a dictionary from normalized reference to summed amounts would reduce repeated lookups to $O(1)$, at the cost of extra memory and a separate index-building step. This was **deferred** because `match()` is a stateless function invoked independently per reference in the contract tests, and the browser app limits inputs to 200 rows.

## Future improvements

- If LedgerMatch is scaled to large merchant batches, `product.evaluate()` could pre-group `events` and `rows` by normalized reference in a single pass instead of filtering `events` and `rows` inside the per-reference loop.

## Scope of measurements

I did not run dedicated timing microbenchmarks, so I make no formal speed or latency claims beyond observing that the 307-test suite runs in `0.003s`.
