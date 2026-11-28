# Optimizations

## Implemented
Describe any improvement to speed, memory use, reliability, clarity, or usability. Include a before-and-after measurement if you have one; do not invent measurements.

1. **O(1) Event Deduplication in `net(events)`:**
   - Used a Python `set` (`seen`) to track processed `event_id` values instead of checking membership in a list (`O(N)` per item) or sorting (`O(N log N)`).
   - This keeps `net()` linear-time `O(N)` and preserves the first-occurrence order without modifying the input list.

2. **Early Guard Clause in `state(capture, refund)`:**
   - Placed invalid boundary checks (`capture <= 0 or refund < 0 or refund > capture`) at the top of the function so bad inputs return `"invalid"` immediately before checking other branches.
   - Improved readability over nested ternary expressions.

3. **Lightweight String Normalization in `match(ref, expected, rows)`:**
   - Normalized references using built-in string methods (`strip().replace("-", "").upper()`) instead of importing and compiling `re` regular expressions.
   - Filtered matching settlement rows once and summed their amounts cleanly.

4. **Measured verification:**
   - Ran `python3 -m unittest discover -v` after all three fixes (record your exact observed test count and time from your terminal, e.g. `Ran 304 tests in ...s — OK`).
   - Also ran `python3 demo.py` to verify bulk processing across the 6,000-line `data.jsonl` dataset.

## Considered but not implemented

1. **Sorting before deduplicating in `net()`:**
   - Takes `O(N log N)` time and changes event ordering; unnecessary when a `set` solves it in `O(N)`.
2. **Regular expressions (`re.sub`) for reference normalization:**
   - Slower and harder to read for simple whitespace/hyphen removal; built-in string methods are sufficient for the current contract.
3. **Indexing settlement rows into a dictionary inside `match()`:**
   - Building a normalized-reference lookup table across all `rows` would speed up repeated queries (`O(1)` per lookup instead of scanning `rows` each time), but `match()` currently processes one `ref` per call so a single pass is simpler.

## Future improvements

1. **Pre-group settlement rows in `product.py`:**
   - Currently `product.evaluate()` scans `rows` for every unique payment reference (`O(P * R)`). Grouping settlement rows by normalized reference once into a `dict` (`collections.defaultdict(list)`) would make `evaluate()` `O(P + R)`.
2. **Persistent storage / database:**
   - Replace in-memory CSV textareas with SQLite or a database for large ledgers beyond the 200-row UI limit.
3. **CSV download / export & visual summary:**
   - Allow finance reviewers like Isha to export the "Follow-up exceptions" table directly as a CSV file.
