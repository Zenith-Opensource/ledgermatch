# Optimizations

## Implemented
The audit trail stores a short summary of each successful run rather than saving payment references or raw input rows. The page displays only the ten most recent runs, which keeps the visible history compact. The full local log remains in `audit_log.txt`.

## Measurements and trade-offs
I did not measure a speed improvement. The feature is intended to improve traceability and usability, not calculation speed. The local log can grow over time and can be edited on the computer, so it is not tamper-proof or a guarantee of formal compliance.

## Future improvement
A future version could add log retention and protected storage if stronger audit requirements are needed.
