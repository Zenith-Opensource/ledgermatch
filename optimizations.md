# Optimizations

## Implemented
- Speed and lookup reliability (`net`): Replaced repeated list scans with an $O(1)$ average-case `set` (`occurred`) to deduplicate event IDs in a single $O(n)$ pass. Across the full 261-test suite (`python3 -m unittest discover -v`), execution completes in `0.005s` with `0` failures.
- Clarity and readability (`net`, `state`, `match`): Replaced the starter one-line generator expression in `net()` with an explicit `for` loop, separated invalid bound checks (`refund < 0` or `refund > capture`) at the top of `state()`, and extracted reference normalization (`.strip().replace("-", "").lower()`) cleanly in `match()` so each branch maps directly to a single contract rule.
- Usability (`product.py` / `workflows.reconcile`): Added a compact single-row "Ledger totals" table (`Total captured`, `Total refunded`, `Total settled`, `Unreconciled count`) so operators can verify macro ledger health at a glance without repeating existing per-payment rows.

## Future improvements
- Batch reconciliation helper: Add a batch function that indexes settlement rows and refund states in one pass when reconciling thousands of payment references at once.
- Persistent storage and CSV export: Back `app.py` with SQLite/PostgreSQL and add a one-click CSV download for Follow-up exceptions so finance teams can export unresolved payouts directly.

