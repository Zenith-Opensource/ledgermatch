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
  - Review, analysis, and polishing of `approach.md`, `challenges.md`, `optimizations.md`, and `ai-usage.md` to remove template placeholders, resolve duplicate headings, and align documentation with the codebase and test outputs.
- **What I accepted:**
  - Cleaned markdown structure, commit table, and verified command outputs in the four documentation files.

## Verification

I verified all code and documentation independently by:
- Tracing small inputs and boundary values by hand (`-1, 0, 1, 999, 1000, 1001` for `state()`; zero-amount and multi-row formatted references for `match()`).
- Running `python3 -m unittest discover -v` after each fix and confirming all 300 supplied tests pass.
- Running `python3 demo.py` to confirm all 6,000 sample operations complete with expected outputs.
