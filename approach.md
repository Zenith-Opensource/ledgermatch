# Approach

## Problem understood

LedgerMatch reconciles a merchant's payment lifecycle records (in integer paise) so a finance team can see which balances match and which items require investigation. Three core workflow functions in `workflows.py` needed fixes, plus one original browser feature (`Total outstanding`):

1. **Duplicate event handling (`net`)**: Payment notifications can arrive more than once with the same event ID. Each event ID must be counted once using signed integer paise (positive for captures, negative for refunds).
2. **Refund classification (`state`)**: Given a positive capture amount and a cumulative refund amount, payments must be classified into four states: `captured`, `partial`, `refunded`, or `invalid` (when the refund is negative or exceeds the capture).
3. **Settlement reconciliation (`match`)**: Settlement rows for a payment reference may use inconsistent casing, outer whitespace, or hyphens, and a single payment may be settled across multiple rows. Matching rows must be summed after reference normalization and classified as `missing`, `matched`, `short`, or `excess`.
4. **Total outstanding summary (`summarize_gaps`)**: Above the exceptions table in the browser UI, show separate totals for under-settled (`Total short (paise)`) and over-settled (`Total excess (paise)`) amounts without netting them together.

## Codebase map

- `workflows.py` — Core reconciliation functions (`net`, `state`, `norm`, `match`).
- `totals.py` — Original feature helper (`summarize_gaps`) computing `(total_short, total_excess)` from exception gaps.
- `product.py` — `evaluate()` parses the three input datasets (`events`, `settled`, `refunds`), validates uniqueness of settlement line IDs and positive capture amounts, calls `net`, `state`, `match`, and `summarize_gaps`, and returns four tables (`Total outstanding`, `Follow-up exceptions`, `All payments`, and `Refund review`).
- `inputs.py` — Input validation helpers (`parse`, `whole`, `yesno`).
- `app.py`, `index.html`, `style.css` — Local Python `HTTPServer` (`127.0.0.1:8765`) serving the browser form, escaping all rendered table values with `html.escape()`, and rendering the HTML tables.
- `demo.py` & `data.jsonl` — Offline batch script running `net`, `state`, and `match` across 6,000 sample records (2,000 per operation).
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py` — 300 supplied contract tests covering `net`, `state`, and `match`.
- `test_totals.py` — 7 regression tests covering `summarize_gaps` and empty-exception handling in `product.evaluate()`.

## Methodology

For each workflow fix, I read the rule in `README.md` / `ISSUES.md`, inspected the starter implementation, solved a small input by hand, compared my hand calculation against the starter output, and tested boundary cases that could break the logic. I fixed one workflow at a time and ran the test suite after each change, then added the `Total outstanding` feature with its own dedicated `unittest` file.

## Plan and fixes

### Fix 1: `net(events)`

- **Starter code:** `return sum(amount for key,amount in events)` — sums every tuple and ignores the event ID.
- **Problem:** Duplicate notifications with the same event ID are counted multiple times.
- **Expected vs. actual:** `net([("c", 1000), ("c", 1000), ("r", -100)])` should return `900`, whereas the starter returned `1900`. Similarly, supplied test `test_net_01` failed with `2000 != 1000`.
- **Fix:** Track seen event IDs in a `set` (`seen`). Skip an entry if `event_id in seen`; otherwise add `event_id` to `seen` and add `amount` to `total`. Because refunds are already signed negative integers, plain addition handles both captures and refunds.
- **Alternative rejected:** Deduplicating by amount. Two distinct events can legitimately have the same amount (for example, `net([("a", 500), ("b", 500)])` must return `1000`, not `500`).

### Fix 2: `state(capture, refund)`

- **Starter code:** `return "refunded" if refund else "captured"` — only checks whether `refund` is non-zero.
- **Problem:** The specification defines four outcomes (`captured`, `partial`, `refunded`, `invalid`), but the starter could only return two. Partial refunds were mislabeled as `refunded`, and negative or over-refunded amounts were not flagged as `invalid`.
- **Expected vs. actual:** `state(1000, 200)` should return `"partial"` and `state(1000, 1001)` should return `"invalid"`. The starter returned `"refunded"` for both.
- **Fix:** Validate out-of-range inputs first (`if refund < 0 or refund > capture: return "invalid"`), then handle `refund == 0` (`"captured"`), `refund == capture` (`"refunded"`), and the remaining in-range values (`"partial"`). Checking `invalid` first guarantees negative or excessive refunds cannot fall into valid branches.
- **Boundaries checked:** `-1`, `0`, `1`, `999`, `1000`, and `1001` against a capture of `1000`.

### Fix 3: `match(ref, expected, rows)`

- **Starter code:** `return "matched" if (ref,expected) in map(tuple,rows) else "missing"` — only returns `"matched"` when a single row matches `(ref, expected)` verbatim, otherwise `"missing"`.
- **Problem:**
  1. Formatting differences such as `"tx-3"` vs. `"TX3"` or surrounding whitespace fail to match.
  2. Split settlement rows for the same reference are never summed (e.g., `500 + 500` does not match `1000`).
  3. `"short"` and `"excess"` outcomes are never returned.
- **Expected vs. actual:** Payment `A` (expected `1000`, rows `[("A", 500), ("A", 500)]`) should return `"matched"`. Payment `B` (expected `1000`, row `[("B", 900)]`) should return `"short"`.
- **Fix:** Added a helper `norm(ref)` (`str(ref).strip().lower().replace("-", "")`) to normalize references consistently. `match()` collects amounts from all rows whose normalized reference equals `norm(ref)`. If no matching rows exist (`if not found`), it returns `"missing"`; otherwise it sums the collected amounts and returns `"matched"`, `"short"`, or `"excess"`.
- **Zero-row edge case:** Checking `if not found` rather than `if paid == 0` ensures a legitimate zero-amount settlement row like `match("tx-3", 0, [("TX3", 0)])` yields `found = [0]` and returns `"matched"` instead of `"missing"`.

### Original feature: Total outstanding (`totals.py` & `product.py`)

- **Goal:** Give the finance team an immediate summary above `Follow-up exceptions` showing total under-settled (`Total short (paise)`) and total over-settled (`Total excess (paise)`) amounts separately.
- **Design:** Added `summarize_gaps(gaps)` in `totals.py` to sum positive gaps into `total_short` and negative gaps (as positive numbers `-gap`) into `total_excess`, ignoring `0` and returning `(0, 0)` for an empty list. In `product.py`, `evaluate()` reuses the existing `expected - settled` gap (`r[3]`) from `exceptions` and prepends a two-row `Total outstanding` table before `Follow-up exceptions`. Because `app.py` renders all tables returned by `evaluate()`, all values go through `html.escape()` automatically.
- **Alternative rejected:** Netting positive and negative gaps into a single balance (`sum(gaps)`). A `+100` shortage and a `-100` excess would cancel to `0`, hiding both reconciliation errors.

## Implementation summary

| Commit | Scope | Files |
|---|---|---|
| `4118092` | Fix duplicate event counting in `net` | `workflows.py` |
| `b00f039` | Fix refund state classification in `state` | `workflows.py` |
| `a2fd6d6` | Fix settlement matching in `match` | `workflows.py` |
| `b06d898` | Extract `norm(ref)` helper for readability | `workflows.py` |
| `acf0db7` | Polish repository documentation | `approach.md`, `challenges.md`, `optimizations.md`, `ai-usage.md` |
| `4e2fc68` | Add Total outstanding feature and unit tests | `totals.py`, `product.py`, `test_totals.py` |

## Verification

### Unit test suite

Before fixes, `STUDENT-START.md` documents a baseline of 56 passing and 244 intentional failures out of 300 tests. After all fixes in `workflows.py` and adding `totals.py` + `test_totals.py`:

```text
$ python3 -m unittest -v test_totals
test_empty_exceptions_in_product_evaluate (test_totals.TotalsTests) ... ok
test_empty_list (test_totals.TotalsTests) ... ok
test_normal_mixed_gaps (test_totals.TotalsTests) ... ok
test_only_excess (test_totals.TotalsTests) ... ok
test_only_shorts (test_totals.TotalsTests) ... ok
test_short_and_excess_do_not_cancel (test_totals.TotalsTests) ... ok
test_zero_gap_ignored (test_totals.TotalsTests) ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.000s

OK
```

```text
$ python3 -m unittest discover
...................................................................................................................................................................................................................................................................................................................
----------------------------------------------------------------------
Ran 307 tests in 0.003s

OK
```

Verbose run (`python3 -m unittest discover -v`) confirms all 300 supplied tests (`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`) plus all 7 tests in `test_totals.py` pass (`ok`).

### Offline batch demo (`demo.py`)

```text
$ python3 demo.py
{'operation': 'net', 'inputs': [[['c', 1000], ['r', 0]]]} => 1000
{'operation': 'net', 'inputs': [[['c', 1001], ['c', 1001], ['r', -1], ['r', -1]]]} => 1000
{'operation': 'state', 'inputs': [100, 0]} => captured
{'operation': 'state', 'inputs': [101, 2]} => partial
{'operation': 'match', 'inputs': ['PAY-0', 100, []]} => missing
{'operation': 'match', 'inputs': ['PAY-1', 101, [['pay1', 40], ['PAY-1', 61]]]} => matched
Processed: {'net': 2000, 'state': 2000, 'match': 2000}
```

### Product evaluation on browser inputs

- **Default example (`FIELDS`):** `product.evaluate()` returns:
  - **Total outstanding:** `[('Total short (paise)', 100), ('Total excess (paise)', 0)]`
  - **Follow-up exceptions:** `[('B', 1000, 900, 100, 'short')]`
  - **All payments:** `[('A', 1000, 1000, 0, 'matched'), ('B', 1000, 900, 100, 'short')]`
  - **Refund review:** `[('A', 'captured'), ('B', 'partial')]`
- **Edge case (changing `S-03,B,900` to `S-03,B,1000`):** `Follow-up exceptions` is empty and **Total outstanding** shows `Total short (paise)` = `0` and `Total excess (paise)` = `0`.
