 # Optimizations

## Implemented
- Duplicate event IDs are tracked in a set, so each event is counted only once. This also keeps the calculation clear as the number of events grows.
- Settlement references are normalized before comparison, so differences in case, hyphens, and outer spaces do not create avoidable mismatches.
- Refund checks handle invalid, zero, partial, and full refund amounts explicitly.
- No before-and-after speed or memory measurements were collected.

## Considered but not implemented
- I considered adding a separate indexing or caching layer for settlement rows. The current assignment data and workflow did not require that extra complexity.
- I did not change the supplied test data or supplied tests.

## Future improvements
- Add performance measurements using larger realistic event and settlement datasets.
- Add clearer input validation messages for malformed references and amounts.
- Add browser checks for more reference-format and refund-boundary examples.