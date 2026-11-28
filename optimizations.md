# Optimizations

## Implemented
- **Exact integer-paise monetary arithmetic & Indian currency formatting:** All reconciliation totals, shortfalls, excesses, missing exposure, and net variances are computed in exact integer paise in `reconciliation.py` (`format_inr`), avoiding binary floating-point rounding drift and formatting INR amounts in Indian numbering groups (e.g., `₹1,00,000.00`).
- **Zero-dependency architecture:** Implemented SQLite persistence (`sqlite3`), CSV parsing, HTTP JSON APIs, SVG donut visualization, and interactive UI using only the Python standard library and vanilla HTML/CSS/JS — keeping total test execution at ~0.02s across 312 tests with zero external packages to install.
- **Single-pass server bootstrap:** `GET /` embeds the initial JSON state safely inside `<script id="initial-state" type="application/json">` (escaping `</` to `<\/`), eliminating an extra round-trip before the dashboard renders while keeping `/api/state` and `/api/*` endpoints available for live updates.
- **Duplicate & validation guards at storage level:** `InvestigationStore` enforces `PRIMARY KEY` on `normalize_ref(ref)` to prevent duplicate investigation rows across differently formatted references (`ord-103` vs `ORD103`), trims and collapses whitespace on notes, and rejects blank notes, invalid statuses, and duplicate identical notes on the same reference.
- **Responsive tabular presentation:** Used `font-variant-numeric: tabular-nums`, truncated monospace reference cells with hover tooltips and raw-input variant hints, and horizontal table scroll containers so large references and currency columns stay aligned.

## Considered but not implemented
- **External charting or frontend build frameworks (Chart.js, React, Tailwind):** Rejected to avoid Node/npm build chains and third-party CDN dependencies in a self-contained Python application; a lightweight inline SVG donut chart and CSS proportional bars fulfill all interactivity and responsiveness requirements without external dependencies.
- **Separate background worker queue for analytics:** Unnecessary at the current batch scale (up to 200 CSV rows per field); analytics compute in sub-millisecond time synchronously per request.

## Future improvements
- **CSV file upload & export:** Support importing merchant/gateway CSV files directly from disk and exporting filtered exception investigation reports (CSV/JSON) with notes and timestamps.
- **Multi-batch historical archive:** Store named reconciliation runs with run-level snapshots in SQLite so finance teams can compare match rates and exception trends across settlement cycles over time.
- **Pagination / virtualization for larger ledgers:** Extend the current 200-row workbench limit with server-side pagination if production batches grow to tens of thousands of rows.
