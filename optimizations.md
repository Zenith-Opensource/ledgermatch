# Optimizations

## Implemented
- Used a set to avoid counting duplicate payment events.
- Improved reference matching by ignoring spaces, hyphens and letter case.
- Updated settlement matching to add amounts from all matching rows.
- Added a Ledger Summary to show total payments, matched payments, follow-up count and pending settlement.
- Added a separate table to display transactions that need follow-up.
- Added regression tests to verify edge cases and prevent previously fixed bugs from returning.

## Considered but not implemented
I initially considered importing the `normalized()` function from `product.py` into `workflows.py`, but this caused a circular import. Instead, I kept the function inside `workflows.py` to avoid unnecessary dependencies.

## Future improvements
- Add payment risk indicators to help merchants identify settlement issues quickly.
- Add filters to view payments by status.
- Support importing payment and settlement data from CSV files.