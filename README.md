# LedgerMatch

A merchant receives two copies of a capture notification, a partial refund and a settlement with a differently formatted reference. Show the finance team which balances agree and which records need investigation.

## Start the browser app

Run `python3 app.py` from the repository root using Python 3.9 or newer (Windows: `py -3 app.py`). Open http://127.0.0.1:8765. See [STUDENT-START.md](STUDENT-START.md) for the full setup.

## Issue 1 · Prevent duplicate postings

Each tuple contains an event ID and signed integer paise. Return the sum of first occurrences. A repeated ID always has the same payload. Negative entries represent refunds.

## Issue 2 · Classify refunds and reversals

Given a positive capture and cumulative refund in paise, return captured, partial, refunded or invalid for negative or excessive refunds. A full reversal uses the full refunded amount.

## Issue 3 · Reconcile settlement records

For one merchant and currency, match the reference ignoring case, hyphens and outer whitespace. Sum distinct settlement rows supplied for that reference. Return missing, matched, short or excess. Inputs already have unique row IDs upstream.

## Your contribution

Fix the three workflows and build one original feature using HTML/CSS and Python. Keep the supplied tests intact and add regression tests. Follow [CONTRIBUTING.md](CONTRIBUTING.md) and the [issue briefs](ISSUES.md).


---

## Exception Investigation Center & Reconciliation Insights Dashboard

### Routes & Endpoints
- `GET /` and `POST /` — Existing CSV reconciliation workbench (preserved).
- `GET /exceptions` — **Exception Investigation Center** UI (overview strip, URL-synced search/filter/sort, slide-over detail panel, append-only notes & status transitions).
- `GET /insights` — **Reconciliation Insights Dashboard** UI (KPIs, interactive SVG donut, Expected vs Settled bars, performance summary, deterministic rule-based insights, priority-ranked Needs Attention queue, recent activity).
- `GET /api/exceptions` — Filtered/sorted reconciliation queue and single-source-of-truth overview counts (`?q=&type=&status=&sort=&dir=&include_matched=`).
- `GET /api/exceptions/<ref>` — Detail view and append-only history for a normalized reference.
- `POST /api/exceptions/<ref>/status` — Server-validated status transition (`open -> investigating -> resolved`, `investigating -> open`, `resolved -> open`).
- `POST /api/exceptions/<ref>/notes` — Append-only note (trimmed, 1–1,000 chars, consecutive duplicate protection).
- `GET /api/analytics` — All Insights Dashboard metrics computed by `analytics_core.py`.

### Persistence & Storage
- Investigation statuses and append-only history are stored locally in stdlib SQLite at `investigations.db` (ignored via `.gitignore`).
- `data.jsonl` is treated as read-only and never modified.
- On startup, corrupt `investigations.db` files are automatically backed up to `investigations.db.bak` and replaced with a clean schema + visible UI warning.

### Running & Testing
```bash
python3 app.py              # http://127.0.0.1:8765 (use --port 8766 if busy)
python3 -m unittest discover -v
python3 demo.py
```
