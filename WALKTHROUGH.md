# LedgerMatch Code Walkthrough & Viva Guide

This guide explains every new module in plain language so you can trace and defend any line of code.

---

## 1. `money.py`
**What it does:** Formats integer paise values as Indian Rupees (`₹`) with Indian digit grouping (`12,34,567.50`) using integer-only math (`// 100` and `% 100`), formats `None` settled values as `"No settlement row"`, and computes safe ratios (`0.0` on empty/zero denominators).

**Worked example:**
- Input: `format_paise(123456750)`
- Calculation: `rupees = 1234567`, `rem = 50`. Tail 3 digits `"567"`, preceding pairs `"12"`, `"34"`.
- Output: `"₹12,34,567.50"`

---

## 2. `exceptions_core.py`
**What it does:** Builds the single canonical list of classified reconciliation records from `data.jsonl` (or any list of `(ref, expected, rows)` tuples) by calling `workflows.normalize_ref` and `workflows.match` — never duplicating matching logic. Provides `compute_overview` (shared by both Exception Center and Insights), `enrich_with_investigations`, and `filter_and_sort_records`.

**Worked example:**
- Input: `[("Pay-49", 500, [("pay49", 200)]), (" PAY49 ", 500, [("PAY-49", 300)])]`
- Processing: Aggregates by normalized key `"PAY49"` -> `expected = 1000`, `rows = [("pay49", 200), ("PAY-49", 300)]`, calls `workflows.match("PAY49", 1000, rows)` -> `"short"`, `settled = 500`, `difference = 500`.
- Output: `{"ref": "PAY49", "display_ref": "Pay-49", "expected": 1000, "settled": 500, "difference": 500, "category": "short", "row_count": 2, ...}`

---

## 3. `investigation_store.py`
**What it does:** Manages SQLite persistence in `investigations.db` with `schema_version = 1`, atomic `BEGIN IMMEDIATE` transactions, corrupt-file backup to `.bak` + clean recovery, server-side status transition validation, trimmed/non-empty/duplicate-protected notes (max 1,000 chars), and an append-only `history` table.

**Worked example:**
- Input: `store.change_status("pay-0", "investigating")` followed by `store.add_note("PAY0", "Checked UTR")`
- Output: Updates `investigations` row for `"PAY0"` (`status = "investigating"`, `note_count = 1`) and appends two UTC-timestamped events in `history`: `status_change (open -> investigating)` and `note ("Checked UTR")`.

---

## 4. `analytics_core.py`
**What it does:** Pure functions that accept classified records, investigations, and recent activity, call `compute_overview` from `exceptions_core.py`, compute all KPIs, algebraic reconciliation identity, category breakdown, expected-vs-settled metrics, up to 5 deterministic ranked insights, priority-ranked `needs_attention`, and `recent_activity`.

**Worked example:**
- Input: 3 records (`PAY-1` missing `1000`, `PAY-2` short `2000` vs `1500`, `PAY-3` excess `3000` vs `3400`)
- Output: `total_expected = 6000`, `total_settled = 4900` (missing excluded), `unsettled_missing_expected = 1000`, `total_shortfall = 500`, `total_excess = 400`, `net_variance = -100`.

---

## 5. `app.py` (Routes & API) + Frontend (`exceptions.html`, `insights.html`, `app.js`, `style.css`)
**What it does:** Keeps `app.py` as a thin HTTP router/JSON serializer serving `/`, `/exceptions`, `/insights`, and `/api/*`. Frontend pages fetch JSON APIs, build DOM safely with `textContent` (preventing XSS), sync filters to URL query parameters, and render inline SVG charts.

---

## 5 Likely Viva Questions & Short Answers

1. **Why is `missing` kept as `settled = None` instead of `0`?**
   Because a settlement row of `₹0` when `expected = 0` is `matched`, whereas no row at all is `missing` and must not inflate `total_settled`.

2. **How do you guarantee Exception Center and Insights Dashboard counts never disagree?**
   Both call the exact same `compute_overview(records, investigations)` function in `exceptions_core.py`, and `test_analytics.py` asserts equality before and after status changes.

3. **Why did you store monetary amounts as integer paise instead of floats?**
   Binary floating-point cannot represent all decimal fractions accurately (e.g. `0.1 + 0.2 != 0.3`). Integer paise guarantees exact reconciliation totals and identity checks.

4. **What happens if a previously investigated reference becomes `matched` in a later dataset?**
   Its history stays in `investigations.db`, the detail view shows `"No longer an exception"`, and `compute_overview` excludes it from `open`/`investigating`/`resolved`/`total_exceptions` counts.

5. **How does the app protect against invalid UI inputs or corrupt storage?**
   Status transitions and notes (blank, >1,000 chars, consecutive duplicates) are enforced on the server in `InvestigationStore`, all user text is rendered with `textContent`, and a corrupt `investigations.db` is backed up to `.bak` and re-initialized cleanly with a warning banner.
