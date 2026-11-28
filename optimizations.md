# Optimizations

## Implemented

- In `net`, I used a `set` instead of a list to track seen event IDs. Lists scan every item on each check, while a set keeps lookups fast in a single pass. I didn't benchmark it, so I'm not claiming any numbers.
- In `match`, I clean up the target reference once and normalize each row's reference on the fly, avoiding an extra copy of the row list.
- In `state`, I put the invalid check first so bad inputs get caught right away and the rest of the conditions stay simple.
- Both the tests and the browser app use the same `workflows.py` functions, so there's no duplicate logic to maintain.

## Considered but not implemented

- Sorting events to spot adjacent duplicates. It's slower and messes with the input order for no reason.
- Using a dictionary to store both event IDs and amounts. A `set` is enough since repeated IDs always have the same payload.
- Using regex to normalize references. I only needed to handle outer spaces, hyphens, and case, so `strip`, `replace`, and `lower` are cleaner.
- Building a separate row dictionary in `match`. It would use extra memory and could hide duplicate matching rows, whereas the current loop sums them directly.

## Future improvements

- Add a check to catch cases where the same event ID shows up with different amounts—the README rules it out, but real data can be messy.
- Add return type hints and basic input validation if these workflows get used outside the test suite.
- Write a quick benchmark script to actually measure `set` vs `list` on large inputs before claiming any speedups.