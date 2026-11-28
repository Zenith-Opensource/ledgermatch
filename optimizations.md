# Optimizations

## Implemented
- Added follow-up notes parsing and validation (`parse_notes`, `MAX_NOTE = 200`) in `product.py` so finance reviewers can attach context (such as bank follow-up details) directly to payment exceptions and all-payments views.
- Used `partition(',')` when splitting a note line so commas inside note text are preserved rather than truncated.
- Validated normalized payment references against `known_refs`, rejected empty notes or notes exceeding `MAX_NOTE`, and joined multiple notes for the same payment reference cleanly.
- Verified workflow behavior and test pass status across the `unittest` suite (`Ran 300 tests` -> `OK`) and browser review flow (`http://127.0.0.1:8765`).

## Considered but not implemented
- Persistent database or file-backed note storage: Deferred to keep the local evaluation prototype self-contained with Python's standard library and deterministic inputs during review and viva.
- Complex multi-column CSV/JSON note upload format: Kept the `reference, note` line format simple and predictable for quick manual review during closing-time checks.

## Future improvements
- Add persistent storage (such as SQLite or a local JSON/CSV store) so follow-up notes survive server restarts and page reloads.
- Add filtering and sorting in the review UI (for example, filtering exceptions by status or sorting by largest outstanding paise difference).
- Add explicit benchmark timing/memory measurements on larger synthetic batches if scaling beyond the current evaluation dataset.
-