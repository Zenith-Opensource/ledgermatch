# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1: Deduplicating Event IDs in net() While Preserving Signed Amounts

- **What happened?**
  In the baseline implementation, `net(events)` was simply `sum(amount for key, amount in events)`. When duplicate capture or refund notifications arrived for the same event ID, the amount was added repeatedly. For example, in `test_net_01` with input `[('c', 1001), ('c', 1001), ('r', -1), ('r', -1)]`, the function returned `2000` instead of the expected `1000`.
- **What did you try first, and what did you observe?**
  I first reproduced `test_net_01` directly with `python -m unittest test_contract.ContractTests.test_net_01`, which failed with `AssertionError: 2000 != 1000`.
- **How did you find the cause?**
  Tracing the input showed that `('c', 1001)` was counted twice ($1001 + 1001 = 2002$) and `('r', -1)` was counted twice ($2002 - 1 - 1 = 2000$). The function lacked any event ID tracking.
- **What change resolved it?**
  Introduced a `seen = set()` tracking set in `net()`. For every `(key, amount)` pair, if `key not in seen`, `key` is added to `seen` and `amount` is added to `total`. Subsequent occurrences of the same event ID are skipped. This preserves signed amounts (refunds remain negative) and counts only the first occurrence in $O(N)$ time.
- **What would you do differently next time?**
  Directly check for event uniqueness requirements in the issue contract before assuming event streams are already pre-deduplicated.

## Challenge 2: Distinguishing Refund States Without Boolean Truthiness Traps

- **What happened?**
  The baseline `state(capture, refund)` was `return "refunded" if refund else "captured"`. It treated any non-zero `refund` as a full refund. In `test_state_01` (`state(101, 2)`), it returned `"refunded"` instead of `"partial"`. In `test_state_04` (`state(104, -1)`), it returned `"refunded"` instead of `"invalid"`.
- **What did you try first, and what did you observe?**
  Running `python -m unittest test_contract.ContractTests.test_state_01` reproduced the failure: `'refunded' != 'partial'`.
- **How did you find the cause?**
  In Python, non-zero numbers evaluate to `True`, so `-1`, `2`, and `104` all triggered the `"refunded"` branch regardless of their relationship to `capture`.
- **What change resolved it?**
  Structured the classification into explicit boundary checks:
  1. `if refund < 0 or refund > capture: return "invalid"`
  2. `if refund == 0: return "captured"`
  3. `if refund == capture: return "refunded"`
  4. `return "partial"`
- **What would you do differently next time?**
  Always write boundary conditions with explicit comparisons rather than Python truthiness shortcuts when implementing status contracts.

## Challenge 3: Distinguishing Zero-Value Settlements from Missing Settlement Lines

- **What happened?**
  When implementing `match(ref, expected, rows)` and the Visual Investigation Studio, there was an important distinction between a payment reference having **no matching settlement lines** (`"missing"`) versus having a matching settlement line with **amount 0** (`"short"` if expected > 0, or `"matched"` if expected == 0).
- **What did you try first, and what did you observe?**
  Initially checking `if not settled:` conflated `settled == 0` (due to zero-value lines) with `len(matching_lines) == 0`.
- **How did you find the cause?**
  In boundary testing, a settlement row `('S-01', 'REF', 0)` was incorrectly classified as `"missing"` instead of `"short"`.
- **What change resolved it?**
  Filtered matching rows into a list `matching = [amount for r, amount in rows if ...]`. Checked `if not matching: return "missing"` first. Only if matching rows exist is `sum(matching)` evaluated.
- **What would you do differently next time?**
  Always check for collection emptiness separately from numeric zero sums.

## Challenge 4: Type Inspection in _as_rows Helper for Studio Tests

- **What happened?**
  During initial test execution of `test_investigation.py`, tests failed with `TypeError: isinstance() arg 2 must be a type, a tuple of types, or a union`.
- **What did you try first, and what did you observe?**
  `_as_rows` attempted to check `all(isinstance(v, t) for v, t in zip(first, types))` where `types` was `[str, whole, int]`.
- **How did you find the cause?**
  `whole` in `inputs.py` is a custom conversion function (`def whole(value)`), not a Python type class. Calling `isinstance(v, whole)` raises a `TypeError`.
- **What change resolved it?**
  Changed `_as_rows` to detect already-parsed numeric data by checking `isinstance(first[-1], int)`. If raw string data is provided, it calls `parse(items, converters, label)` as intended.
- **What would you do differently next time?**
  Inspect converter signatures in `inputs.py` before writing type-checking assertions.
