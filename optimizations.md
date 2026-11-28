# Optimizations

## Implemented
Event processing uses a set for event-ID deduplication, avoiding repeated membership scans. Reference normalization is centralized in a helper. Reconciliation sums only rows with a normalized matching reference. These choices improve clarity and reduce redundant event processing; no timing claim is made.

## Considered but not implemented
A precomputed settlement index keyed by normalized reference could improve reconciliation performance on very large inputs. It was not added to keep the changes focused.

## Future improvements
Persist investigation notes, add timestamps and author attribution, and build a settlement lookup index if measured workloads justify it.
