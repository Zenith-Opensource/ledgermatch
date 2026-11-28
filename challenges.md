# Challenges

## Challenge 1: Mapping finance terminology to function contracts

- **What happened?** The project guides use payment domain terms—*capture notification*, *settlement*, *reconciliation*, *net*, and *signed amount (paise)*—and it was not immediately obvious how each term mapped to the functions in `workflows.py`.
- **What did I try first, and what did I observe?** After reading `README.md` once, I still could not clearly separate which rules belonged to which function or how `product.py` combined them.
- **How did I find the cause?** I worked through the default Payment `A` and Payment `B` example from `product.py` by hand and traced each step from input rows to the output tables (`Follow-up exceptions`, `All payments`, and `Refund review`).
- **What change resolved it?** Before editing any code, I wrote down a plain input/output summary for each of the three functions (`net()`, `state()`, and `match()`) and verified how `evaluate()` calls them.
- **What would I do differently next time?** Trace the repository's concrete example by hand before reading or modifying code.

## Verification and boundary checks

No other major blockers occurred while fixing the three workflows or adding the **Total outstanding** feature. To confirm the fixes and the new feature were complete and free of edge-case regressions, I checked:

- **Target tests and full suite:** Verified `python3 -m unittest -v test_totals` passes all 7 tests and `python3 -m unittest discover -v` passes all 307 tests (`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, and `test_totals.py`).
- **Offline dataset:** Ran `python3 demo.py` across all 6,000 records in `data.jsonl` (`2,000` each for `net`, `state`, and `match`).
- **Hand-checked boundary cases:**
  - `net()`: repeated event IDs with negative refunds, and distinct event IDs sharing the same amount (`[("a", 500), ("b", 500)]` -> `1000`).
  - `state()`: boundary values `-1` (`invalid`), `0` (`captured`), `1` (`partial`), `999` (`partial`), `1000` (`refunded`), and `1001` (`invalid`) for a capture of `1000`.
  - `match()`: empty settlement list vs. a legitimate zero-amount settlement row (`match("tx-3", 0, [("TX3", 0)])` -> `"matched"`), case/hyphen/whitespace differences, and multi-row aggregation (`500 + 500` -> `"matched"`).
  - `summarize_gaps()` & `product.evaluate()`: empty list (`[] -> (0, 0)`), shorts only (`[50, 50] -> (100, 0)`), excess only (`[-70] -> (0, 70)`), zero gap ignored (`[0, 100] -> (100, 0)`), non-cancelling opposite gaps (`[100, -100] -> (100, 100)`), and empty browser exceptions (`(0, 0)` without crashing).
