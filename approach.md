# Approach

## Problem understood
For the first issue (Prevent duplicate postings), I was supposed to not add the amount of the duplicated keys.

## Codebase map
* `workflows.py`: Contains the core `net(events)` where the bug was.
* `test_contract.py` (and the `unittest` suite): Calls `net(events)` directly to verify expected balances against the contract.

## Plan
* Replace the starter generator expression in `net(events)` with a loop that tracks seen event IDs in a `set()` which i named (`occurred`).
* Add `amount` to `total` only when `key` is not in `occurred`, then add `key`.

## Implementation summary
* Issue 1 (`workflows.py`): Updated `net(events)` to deduplicate incoming `(key, amount)` tuples using a `set` so repeated event IDs are skipped.

## Verification
* Ran `python3 -m unittest discover -v` before and after updating `net(events)`.
* Observed result: Total suite failures dropped from `244` (56 passing) down to `159` (141 passing), confirming the `net` contract tests pass.
