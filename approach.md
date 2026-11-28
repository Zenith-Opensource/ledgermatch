# Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.

## Codebase map
List the files or modules you inspected and explain how data moves through the application.

## Plan
Describe the implementation steps and why you chose them. Include important alternatives you considered.

## Implementation summary
Link each change to its GitHub issue, commit, or PR file. Explain how the pieces fit together.

## Verification
List commands run, tests added or changed, and observed results. Include screenshots or sample output where useful.


---

## Addendum: Exception Investigation Center & Reconciliation Insights Dashboard

### Architecture & Data Flow

```
data.jsonl (read-only) ──▶ exceptions_core.py (uses workflows.normalize_ref & workflows.match)
                                   │
                                   ▼
investigations.db (SQLite) ──▶ investigation_store.py ──▶ analytics_core.py
                                   │                            │
                                   └──────────▶ app.py ◀────────┘
                                                  │
                              ┌───────────────────┼───────────────────┐
                              ▼                   ▼                   ▼
                         index.html        exceptions.html      insights.html
                        (Workbench)      (Investigation UI)    (Analytics UI)
```

### Section 7 Definitions (Used Identically Everywhere)
- **Total records**: Count of distinct normalized references (`normalize_ref(ref)`) being reconciled; duplicate input entries for the same normalized ref are aggregated before classification.
- **Categories**: `matched`, `missing`, `short`, `excess` (delegated to `workflows.match`). `Exceptions = missing + short + excess`.
- **Success rate / Exception rate**: `matched / total_records * 100` and `exceptions / total_records * 100` (1 decimal place, safe `0.0` on empty datasets via `money.safe_ratio`).
- **Total expected**: Sum of `expected` paise across all reconciled records.
- **Total settled**: Sum of `settled` paise over records that have settlement rows (`missing` records have `settled = None`, render as `"No settlement row"`, and contribute nothing to settled totals; their expected value is reported separately as **Unsettled expected value**).
- **Total shortfall / Total excess / Net variance**: `sum(expected - settled)` over `short` records; `sum(settled - expected)` over `excess` records; `net_variance = settled - expected` over records with settlement rows.
- **Reconciliation identity**: `total_expected == settled_on_matched + settled_on_short + shortfall_on_short + expected_on_excess + expected_on_missing`.
- **Unresolved vs Resolved**: `Unresolved = open + investigating`. `Resolved` records remain classified as exceptions and never convert to `matched`.

### Persistence & Status/Notes Model
- **SQLite (`investigations.db`)**: Pure stdlib `sqlite3` with `schema_version = 1`, `BEGIN IMMEDIATE` atomic transactions, and `.bak` backup recovery on corrupt database detection.
- **Allowed status transitions**: `open -> investigating`, `investigating -> resolved`, `investigating -> open`, `resolved -> open`. Enforced server-side in `InvestigationStore.change_status`.
- **Notes & history**: Notes are trimmed, non-empty, <= 1,000 chars, stored with UTC ISO-8601 timestamps, and reject consecutive identical notes per normalized ref. All events (`status_change` and `note`) are append-only.
- **Currency formatting**: Pure integer arithmetic in `money.py` (`100` paise = `₹1`) with Indian digit grouping (`₹1,00,000`, `₹12,34,567.50`).
