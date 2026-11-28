# Challenges

## Understanding the existing code and data flow

The repository separates the workflow functions in `workflows.py`, reconciliation assembly in
`product.py`, and server rendering in `app.py`. The main learning step was tracing the balance
tuple returned by `evaluate()` into `app.render()` and determining that the tuple shape should
remain unchanged.

The resolution was to leave the existing tuple structure intact and add a separate evidence
dictionary helper rather than replacing or expanding every balance tuple.

## Preserving contracts and supplied tests

Bug fixes could have accidentally changed the signature or return shape of an existing
function. The implementation kept `net(events)`, `state(capture, refund)`, and
`match(ref, expected, rows)` unchanged and limited each fix to its own workflow behavior.
Original supplied test assertions and datasets were kept intact; regressions were added as
focused tests.

## Deduplicating events without deduplicating equal amounts

The duplicate-event bug required tracking event IDs rather than amounts, because two different
event IDs may legitimately carry the same paisa amount. A set of seen IDs in `net()` addresses
this directly while preserving integer signed arithmetic.

## Split settlement aggregation

Before the settlement fix, matching was exact and only one `(reference, expected)` tuple was
tested. Normalizing both the requested reference and settlement references, then summing
all normalized matches in one pass, resolved split settlement rows. Equal amounts remain
separate because every row contributes to the aggregate.

## Missing versus present zero settlement rows

A sum alone cannot distinguish an absent reference from a present row with amount zero.
The match implementation and evidence helper track `found`/`bool(rows)` independently of the
integer aggregate. This is important for an expected zero amount: an absent reference is
`missing`, while a present zero row is `matched`.

## Consistent reference normalization

The codebase uses trimming, hyphen removal, and uppercase conversion. The feature helper
reuses `product.normalized()`, while `workflows.match()` uses the equivalent normalization
inside its function. Keeping those rules aligned prevents settlement evidence from disagreeing
with the reconciliation result.

## Safe HTML evidence rendering

Because references and line IDs originate in user-entered data, every dynamic value passed
through the evidence renderer is escaped with the existing `html.escape` approach before
being inserted into HTML. Tests verify that raw HTML tags are not emitted.

## Native browser interaction

No client-side framework or JavaScript dependency was needed. Native `<details>/<summary>`
elements provide the expandable interaction while preserving the server-rendered architecture.
