# Approach

## Problem understood
LedgerMatch processes payment notifications (`events`), settlement lines (`settled`), and refund records (`refunds`) in integer paise. While the core `workflows.py` functions (`net`, `state`, `normalize_ref`, `match`) accurately detect duplicate events, refund states, and settlement mismatches, the original starter UI only rendered static HTML tables after a form post and lacked:
1. A workflow to triage, filter, annotate, and track resolution status for reconciliation exceptions.
2. An executive analytics view summarizing match rate, discrepancy exposure, and data-backed operational insights.

## Codebase map
- `workflows.py` — Preserved untouched. Provides `net(events)`, `state(capture, refund)`, `normalize_ref(value)`, and `match(ref, expected, rows)`.
- `inputs.py` — Preserved untouched. Provides CSV row parsing and non-negative integer validation (`parse`, `whole`, `yesno`).
- `product.py` — Preserved backwards-compatible `TITLE`, `PROMPT`, `FIELDS`, and `evaluate(data)` entry points.
- `demo.py` — Preserved offline CLI runner over `data.jsonl`.
- `reconciliation.py` — New calculation and analytics module built strictly on top of `workflows.py` and `inputs.py`. Handles CSV input parsing, per-reference reconciliation with deduplication audit metadata, exact-integer INR formatting (`format_inr`), combined exception filtering/sorting, KPI aggregation, breakdown proportions, deterministic `Reconciliation Insights`, and attention ranking.
- `storage.py` — New SQLite persistence layer (`InvestigationStore`) managing `investigations`, `investigation_notes`, `investigation_history`, and `workspace_state` in `ledgermatch.db` (or a configurable DB path for testing).
- `app.py` — Upgraded standard-library `HTTPServer` serving `index.html`, `style.css`, `app.js`, classic `POST /` form submissions, and JSON endpoints (`/api/state`, `/api/reconcile`, `/api/workspace/preset`, `/api/exceptions/status`, `/api/exceptions/notes`, `/api/health`).
- `index.html`, `style.css`, `app.js` — Single-shell responsive UI with three views (Insights & Analytics Dashboard, Exception Investigation Center, Workbench & Ledger), interactive SVG donut chart, Expected vs Settled comparison, slide-over Exception Detail Drawer, and Light/Dark theme toggle.
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py` — Preserved 300 baseline contract and scale tests untouched.
- `test_features.py` — New unit, persistence, HTTP handler integration, and regression tests covering both features.

## Plan
1. **Preserve core workflows & contracts:** Keep `workflows.py`, `inputs.py`, `demo.py`, `product.evaluate()`, and all 300 baseline tests untouched.
2. **Single reconciliation engine:** Build `reconciliation.py` directly on `workflows.net`, `workflows.state`, `workflows.normalize_ref`, and `workflows.match` so the Dashboard, Exception Center, and Workbench share identical classifications and exact integer-paise arithmetic.
3. **Lightweight zero-dependency persistence:** Use Python's built-in `sqlite3` keyed on `normalize_ref(ref)` so investigation statuses (`open`, `investigating`, `resolved`), chronological notes, audit history, and active CSV batches persist across browser refreshes and server restarts without duplicate records.
4. **Interactive fintech UI:** Upgrade `index.html`, `style.css`, and `app.js` using a deep forest green & warm ivory palette (with dark mode toggle), interactive drill-downs from analytics into filtered exception views, and a slide-over investigation drawer.
5. **Verify thoroughly:** Run the full `unittest` suite, `demo.py`, and live browser checks.

## Implementation summary
- **Feature 1 — Exception Investigation Center:**
  - Classifies exceptions into `missing`, `short`, and `excess` while keeping `matched` records in the overall ledger (`All Payments`) and never reclassifying resolved exceptions as `matched`.
  - Displays dynamic overview counts (Total, Open, Investigating, Resolved, Missing, Short, Excess), searchable/filterable/sortable exception table, inline status selector, and a slide-over detail drawer showing real input events (including duplicate flags), settlement lines, refund review state, validated note creation (rejecting blank and duplicate notes), and chronological investigation history.
- **Feature 2 — Reconciliation Insights & Analytics Dashboard:**
  - Computes 6 KPI cards (Total Transactions, Matched, Unmatched/Exceptions, Success Rate with zero-division guard, Total Shortfall, Total Excess) in exact INR formatting.
  - Renders an interactive SVG Donut Chart for Exception Breakdown, an Expected vs Settled comparison with exact variance bridge (`Settled - Expected = Excess - (Missing + Shortfall)`), Reconciliation Performance breakdown, deterministic `Reconciliation Insights`, and an Attention & Priority Queue.

## Verification
- `python3 -m unittest discover -v`: **312 tests passed** (300 existing contract/scale tests + 12 new feature, persistence, HTTP handler, and regression tests).
- `python3 demo.py`: Exited 0, processed `{'net': 2000, 'state': 2000, 'match': 2000}` from `data.jsonl`.
- Live browser check (`http://127.0.0.1:8766`): Verified Flows A, B, and C, persistence across full page reload, dark/light mode toggle, and zero JS/console or network errors. Two CSS bugs discovered during browser verification (hidden drawer occlusion and mobile horizontal overflow on Exception Center) were fixed in `style.css`; note that a follow-up browser re-check was blocked by subagent quota (`RESOURCE_EXHAUSTED` 429).
