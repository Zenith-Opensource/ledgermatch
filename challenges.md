# Challenges

## Two different meanings of duplicate

Payment notifications are deduplicated by event ID, while distinct settlement lines must all count even when their amounts match. The existing `net()` fix uses a set of IDs; `match()` adds every matching settlement row. Regression tests cover distinct events with equal amounts and repeated negative refund events.

## Missing versus zero settlement

A zero total does not prove a settlement is missing. `match()` keeps a separate presence flag. A present zero-value row against expected zero is `matched`; no matching row is `missing`. The investigation explanation preserves that distinction rather than treating every zero total as missing.

## Correcting a label without breaking the contract

The Student Guide requires `excess payout` in the interface, while supplied tests expect `workflows.match()` to return `excess`. The correction translates the label in `product.evaluate()`, keeping the numeric difference unchanged. For expected 1,000 and settled 1,100, the difference remains -100. Product, rendered-table and HTTP tests protect this behavior.

## Keeping priority and payment order separate

Sorting every result would make the complete ledger jump around. Smart Exception Triage sorts only the follow-up list by absolute difference. Python's stable sort retains the input order when two discrepancies have equal priority. The complete All payments table retains its original order. Regression coverage checks these rules and the empty-exceptions case.

## Keeping investigation selection valid

A payment selected before an input edit may no longer exist afterwards. The dashboard checks the selection against the current payments and falls back to the first row in All payments. Every current payment remains selectable. Explanations use the computed row so amounts and status stay consistent with the reconciliation table.

## Testing the real application

`evaluate()` accepts lists of CSV columns, while `render()` accepts textarea strings and applies additional validation. A completely blank settlement section is invalid; a missing payment settlement is reproduced by retaining another valid settlement row. Tests use these actual rules instead of guessed input shapes. The earlier 318-test run and ten browser smoke scenarios are recorded separately from the new feature verification in [approach.md](approach.md).

## Keeping evidence accurate

The starter was reproduced from `0fc2a4f`: 56 passed and 244 failed. Supplied tests and data remain unchanged. Older intermediate counts and authentication stories were not used as new evidence. AI assistance is disclosed in [ai-usage.md](ai-usage.md). Final test and feature-browser results are recorded only after execution; no performance benchmark or final submission result is claimed.
