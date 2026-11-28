# Optimizations

## Implemented
Describe any improvement to speed, memory use, reliability, clarity, or usability. Include a before-and-after measurement if you have one; do not invent measurements.

## Considered but not implemented
Describe other options and why you did not implement them within the evaluation scope.

## Future improvements
List the next improvements you would make with more time, data, or production infrastructure.


---

## Addendum: Optimizations & Reliability Choices

### Implemented
- **Dataset mtime/size caching (`LedgerAppState.records`)**: `app.py` caches the parsed and classified 2,000 `match` records from `data.jsonl` keyed on `(st_mtime_ns, st_size)` so interactive filter/detail/analytics requests avoid re-reading and re-parsing 415 KB of JSONL on every click while still invalidating immediately if `data.jsonl` changes.
- **SQLite index on `history(ref, id)`**: Keeps per-reference detail history and consecutive-duplicate note checks fast without scanning the full table.
- **DocumentFragment batch rendering (`app.js`)**: Renders filtered exception table rows into a single `DocumentFragment` before attaching to `<tbody>` to avoid repeated layout reflows across 1,500+ rows.
- **Zero-dependency inline SVG & system fonts**: Zero external network requests or build steps; charts scale smoothly via `viewBox`.

### Considered but not implemented
- **Client-side pagination / virtual scrolling**: Rendering 1,500 rows via `DocumentFragment` was responsive during live browser testing, so server-side pagination was deferred to keep `Ctrl+F` and instant URL-state filtering simple.
- **Separate normalized SQLite table for `data.jsonl`**: Keeping `data.jsonl` read-only and caching classified records in memory preserves the protected input file requirement and avoids syncing two sources of truth.
