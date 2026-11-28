# Optimizations

## Implemented
- **$O(1)$ Event Deduplication Lookup (`workflows.py`):** Used a Python `set` (`seen_ids`) inside `net()` so checking whether an `event_id` has already been processed runs in $O(1)$ average time ($O(N)$ overall per event list) rather than scanning previously seen items in $O(N^2)$ time.
- **Single-Pass Orphan Reference Filtering (`product.py`):** Built `known_event_refs` as a `set` so identifying unlinked settlement lines runs in $O(1)$ per row rather than nested linear scans.
- **Deterministic Priority Triage (`product.py`):** Sorted open exceptions using `key=lambda r: (-abs(r[3]), r[0])` so the finance reviewer immediately sees the highest-value discrepancies at the top of the exceptions table with deterministic alphabetical tie-breaking.
- **Verification on Supplied Dataset:** Executed `python3 demo.py` across all 6,000 synthetic records (`2,000` `net`, `2,000` `state`, `2,000` `match`) and verified all 309 unit tests (`300` supplied + `9` new regression/feature tests) pass cleanly.
- **Trade-off:** Maintaining `seen_ids` and `known_event_refs` sets requires $O(U)$ auxiliary memory (where $U$ is the number of unique IDs/references) in exchange for linear $O(N)$ runtime and zero mutation of the caller's input sequence.

## Considered but not implemented
- **Subset-sum multi-row orphan matching:** Matching combinations of 2 or more orphan rows against a single shortfall was considered, but deferred to avoid $O(2^K)$ exponential blowup and false-positive suggestions when multiple small fee rows exist. Exact single-row matching keeps suggestions deterministic and $O(K)$.

## Future improvements
- **CSV / JSON Export Endpoint:** Add a `/export.csv` download route in `app.py` so reviewers can download the Shift Handover Summary and Orphan Settlements report directly as a spreadsheet.
- **Persistent Audit Log:** Store reviewer follow-up notes with timestamps in a local SQLite database (`sqlite3` from Python's standard library) so notes persist across server restarts.
