# Optimizations

## Implemented
Used a set to avoid counting duplicate payment events.
Improved reference matching by ignoring spaces, hyphens and letter case.
Updated settlement matching to add amounts from all matching rows.

## Considered but not implemented
I initially considered importing the normalized() function from product.py into workflows.py, but this caused a circular import.
Instead, I kept the function inside workflows.py to avoid unnecessary dependencies.

## Future improvements
Add a new feature to make payment tracking more useful for merchants.