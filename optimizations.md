# Improvements and Trade-offs

**Name: Naman Chaudhary**

## Improvements in the updated code

- **Event-ID tracking:** a set is used to check whether an event has already been included, instead of repeatedly counting duplicate events.
- **Reference normalization:** the matching logic uses a shared normalization approach (trim whitespace, remove hyphens and ignore case) so differently formatted references can be compared consistently.
- **Settlement aggregation:** amounts from rows with matching normalized references are added together before reconciliation.

These choices make the logic more straightforward and avoid unnecessary repeated work. I have not recorded a benchmark, so I am not claiming a measured speed improvement.

## An improvement I considered but did not implement

A lookup/index of settlement rows keyed by normalized reference could help when reconciling a very large number of payments. I left this out to keep the change focused; it would be worth considering after measuring performance on larger inputs.

## Possible future work

- Save investigation notes persistently rather than keeping them only in the current report/workflow.
- Add timestamps and reviewer attribution to notes.
- Build and benchmark a settlement-reference index if larger datasets make it necessary.
