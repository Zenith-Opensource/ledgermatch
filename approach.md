# Approach

## Problem understood
A campus shop finance reviewer (Isha) needs to reconcile payment events, refund states, and settlement payouts at closing time. In the starter code, duplicate webhook notifications inflated expected sales, partial and invalid refunds were misclassified, and settlement reconciliation failed when references had formatting differences (case, hyphens, outer whitespace) or arrived as multiple split transfers. Furthermore, the starter `product.py` only iterated over references present in `events`, meaning unlinked ("orphan") bank settlement lines—such as adjustment transfers with modified references or unrecorded payouts—were silently dropped from the UI.

## Codebase map
- `workflows.py`: Core pure-Python business logic (`net`, `state`, `match`).
- `inputs.py`: Input parsing and integer/non-negative validation helpers (`parse`, `whole`).
- `product.py`: Bridges parsed CSV inputs to `workflows.py`, builds reconciliation tables, detects orphan settlements, suggests shortfall recovery matches, and attaches reviewer notes.
- `app.py`, `index.html`, `style.css`: Python `http.server` web frontend receiving form POST data, escaping HTML, and rendering tables.
- `demo.py` & `data.jsonl`: Offline runner executing 6,000 synthetic records (2,000 per workflow).
- `test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`, `test_feature_triage.py`: Automated `unittest` suites.

## Plan
1. Fix `net()` using a `set` of seen event IDs to deduplicate retries while keeping distinct IDs with identical amounts.
2. Fix `state()` by validating invalid boundaries (`capture <= 0`, `refund < 0`, `refund > capture`) before classifying `captured`, `partial`, and `refunded`.
3. Fix `match()` by normalizing references (`strip()`, removing `-`, `.lower()`), summing all matching settlement rows without amount deduplication, and classifying `missing`, `matched`, `short`, and `excess`.
4. Extend `product.py`, `app.py`, `index.html`, and `style.css` to add **Orphan Settlement Detection, Shortfall Auto-Recovery Hints, Priority Exception Triage & Reviewer Follow-Up Notes**.
5. Add `test_feature_triage.py` covering boundary regressions and normal/edge cases for the new feature.

## Implementation summary
- **Issue 1 (`net` in `workflows.py`):** Added `seen_ids = set()` so each `event_id` is summed on first occurrence only.
- **Issue 2 (`state` in `workflows.py`):** Added explicit boundary guards returning `invalid`, `captured`, `partial`, or `refunded`.
- **Issue 3 (`match` in `workflows.py`):** Added `_normalize_ref()` and summed all matching settlement rows, distinguishing `missing` (no rows) from `matched` (sum equals expected, including `0 == 0`), `short`, and `excess`.
- **Original Feature (`product.py`, `app.py`, `index.html`, `style.css`):** Added `find_recovery_suggestion()`, `diagnose_discrepancy()`, `parse_notes()`, an `Orphan / Unlinked Settlements (Ghost Payouts)` table, priority sorting by `(-abs(diff), ref)`, a `Shift Handover Summary` table, an optional `notes` field, and a `Reset example` link.

## Verification
- Baseline before edits: `python3 -m unittest discover -v` -> `Ran 300 tests` (`56 pass / 244 fail`).
- After fixes and feature tests: `python3 -m unittest discover -v` -> `Ran 309 tests` (`OK`, 0 failures).
- Offline dataset check: `python3 demo.py` -> `Processed: {'net': 2000, 'state': 2000, 'match': 2000}`.
- Browser verification (`python3 app.py` at `http://127.0.0.1:8765`): Verified default example (Payment A matched at 1,000 paise; Payment B short by 100 paise with auto-match suggestion for orphan line `S-04` (`B-ADJ`) of 100 paise), B=1,000 (0 exceptions), and B=1,100 (excess payout by 100 paise).
