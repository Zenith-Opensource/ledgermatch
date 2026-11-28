# Optimizations

## Implemented

- **Event deduplication:** `net` uses a set of event IDs. Memory is proportional to the number of unique events, and repeated IDs are ignored in constant-time lookup.
- **Settlement aggregation:** `match` scans settlement rows once and sums only normalized matches. It also tracks presence separately, so a single zero settlement row is not considered missing.
- **Backend-owned dashboard totals:** `product.evaluate` calculates overview and reconciliation values from the same parsed inputs as the workflow tests. The browser only displays them.
- **Simple local persistence:** Follow-up notes use a JSON list file, avoiding database setup and dependencies.
- **Input limits:** The existing 200-row and 64 KB limits remain, preserving a small and predictable server.
- **Responsive UI:** CSS media queries retain the existing HTML structure on narrow screens.

No timing or memory benchmarks were required or measured. The suite changed from 56/300 passing before fixes to 300/300 passing after fixes; this is test evidence, not a performance measurement.

## Considered but not implemented

- A database was not added because a JSON file is sufficient for a local classroom app.
- JavaScript was not added for live re-runs because the existing form POST flow is simple and beginner-friendly.
- Additional test files were not created because the evaluation explicitly requested use of the original suite without extra tests.

## Trade-offs and future improvements

The JSON file is not suitable for concurrent multi-user production use and can be overwritten by simultaneous processes. A production system could use a database and locking. Larger datasets could benefit from indexing normalized references and an API endpoint, but that would add complexity beyond this assignment.

The dashboard could later add note deletion and note timestamps, but deletion and audit history were not required and would expand scope.
