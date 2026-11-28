# Optimizations

No benchmark suite or performance measurement was performed, so this document does not claim
measured speed or memory improvements.

## Set-based event deduplication

`net()` stores first-seen event IDs in a set and adds the associated integer amount once.
The benefit is clear duplicate detection and linear-time iteration. The trade-off is memory
proportional to the number of distinct event IDs, and this approach assumes event ID equality
is the intended duplicate key.

## Settlement aggregation in one pass

`match()` normalizes the requested reference once, then iterates settlement rows once. Each
matching amount is added directly and a separate `found` flag distinguishes absence from zero.
The benefit is simple \(O(n)\) processing and no floating-point arithmetic. It does not
deduplicate rows or amounts, so every settlement line contributes.

## Reusing reference normalization

Both reconciliation assembly and evidence retrieval normalize with trimming, hyphen removal,
and uppercase conversion. This avoids different interpretations of `" PAY-A "`, `"pay-a"`,
and `"PAYA"` in the result and evidence views. The trade-off is duplicate normalization
implementations in `workflows.match()` and `product.normalized()`; a shared public helper could
reduce this duplication, but changing the workflow module is outside this documentation-only
stage and would require a separate implementation decision.

## Separating evidence retrieval from reconciliation logic

`settlement_evidence()` returns independent evidence data without changing `evaluate()`'s
existing five-element balance tuples. This preserves existing callers and keeps evidence IDs,
original references, amounts, aggregate, and presence explicit. The trade-off is that evidence
is parsed and grouped separately for browser rendering, although it uses the same normalized
reference rules and aggregate calculation.

## Native HTML details elements

The exception interface uses `<details>` and `<summary>` rather than JavaScript state or an
additional dependency. Benefits include progressive browser support, keyboard-accessible
disclosure behavior, and no custom open/close state in `app.py`. The trade-off is less control
over animation and interaction than a JavaScript component.

## Responsive styling and HTML escaping

CSS uses the existing section/table layout and adds responsive exception grids, short/excess
colors, evidence tables, and a missing-evidence state. Dynamic values are escaped before
HTML interpolation in `app.py`. The benefit is consistent presentation and safer user-entered
content; a trade-off is that server-rendered HTML does not provide the richer client-side
filtering or sorting a JavaScript interface could offer.

## Future improvements

With more time, the project could expose a shared normalization helper, add named result
structures instead of tuple indexes, or provide pagination for large settlement evidence.
These changes are not included here because they would alter the existing contract or add scope
beyond the evaluation.
