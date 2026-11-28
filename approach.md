# Approach

## Problem understood
* Issue 1 (Prevent duplicate postings): Duplicate event IDs were inflating totals; `net(events)` should only add the amount for the first occurrence of each key.
* Issue 2 (Refund states): `state(capture, refund)` only returned `"refunded"` or `"captured"` when it should return states based on conditions `"captured"` (`0`), `"partial"` (`refund < capture`), `"refunded"` (`refund == capture`), and `"invalid"` (`refund < 0` or `refund > capture`).

## Codebase map
* `workflows.py`: Contains the core `net(events)` and `state(capture, refund)` functions where the bugs were.
* `test_contract.py` (and the `unittest` suite): Calls `net` and `state` directly to verify expected outputs against the contract.

## Plan
* Issue 1: Replace the starter generator expression in `net(events)` with a loop that tracks seen event IDs in a `set()` (`occurred`), adding `amount` to `total` only on the first occurrence of `key`.
* Issue 2: Validate invalid bounds (`refund < 0` or `refund > capture`) first in `state(capture, refund)` before checking `"captured"` (`refund == 0`), `"refunded"` (`refund == capture`), and `"partial"`.

## Implementation summary
* Issue 1 (`workflows.py`): Updated `net(events)` to deduplicate incoming `(key, amount)` tuples using a `set` so repeated event IDs are skipped. Commit: (https://github.com/Tryhard-1/ledgermatch/commit/aabd92ccf7874867cdb1bed62da6bb4ab83f5fe7)
* Issue 2 (`workflows.py`, `test_contract.py`): Updated `state(capture, refund)` to reject negative or excessive refunds as `"invalid"` and accurately return `"captured"`, `"partial"`, or `"refunded"`.

## Verification
* Ran `python3 -m unittest discover -v` before and after updating `net(events)`.
* Issue 1 result: Suite failures dropped from 244  down to 159.
* Issue 2 result: Suite failures dropped from 159  down to 84.