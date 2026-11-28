# AI Tool Use

- **Tools used:** Claude (chat), Antigravity

## Claude (chat)

- **What I asked for:**
  - Plain-language explanation of the problem statement and payment/reconciliation terms.
  - Review of the three starter functions (`net`, `state`, `match`) to understand why each failed against the specification.
  - Suggested structure for the repository markdown documentation.
- **What I accepted:**
  - Using a `seen` `set` of event IDs in `net()`.
  - Ordering `state()` branches with the `invalid` bounds check (`refund < 0 or refund > capture`) first.
  - Normalizing references and summing all matching settlement rows in `match()`.
- **What I changed or rejected:**
  - Rejected deduplicating by amount in `net()`, since distinct event IDs can share the same amount (e.g., `[("a", 500), ("b", 500)]` must sum to `1000`).
  - Extracted reference normalization into a separate `norm(ref)` helper in `workflows.py` for readability, and explicitly checked `if not found` rather than `paid == 0` so zero-amount settled rows return `"matched"` instead of `"missing"`.

## Antigravity

- **What I asked for:**
  - Review, analysis, and polishing of `approach.md`, `challenges.md`, `optimizations.md`, and `ai-usage.md` to remove template placeholders, resolve duplicate headings, and reflect all implemented code and tests accurately.
  - Implementation and tests for the **Total outstanding** feature (`totals.py`, minimal table integration in `product.py`, and `test_totals.py`) along with a plain-language explanation of every line.
- **What I accepted:**
  - `summarize_gaps(gaps)` in `totals.py` separating positive (`Total short (paise)`) and negative (`Total excess (paise)`) gaps without netting, reusing `r[3]` (`expected - settled`) in `product.py`, and the 7 `unittest` cases in `test_totals.py`.
  - Updated markdown documentation matching the final commits and verified outputs.
- **What I rejected:**
  - Rejected an earlier, more complex feature prototype (`Detective Mode`) and reverted it so the submission stays focused on a minimal, easy-to-defend `Total outstanding` feature.

## Verification

I verified all code and documentation independently by:
- Tracing small inputs and boundary values by hand (`-1, 0, 1, 999, 1000, 1001` for `state()`; zero-amount and multi-row formatted references for `match()`; mixed/empty/non-cancelling gaps for `summarize_gaps()`).
- Running `python3 -m unittest -v test_totals` (7 tests passing) and `python3 -m unittest discover -v` (307 tests passing).
- Running `python3 demo.py` to confirm all 6,000 sample operations complete with expected outputs.
- Testing the browser outputs via `app.render()` / `product.evaluate()` for both the default exception case and the zero-exception case (`B` settled changed from `900` to `1000`).
