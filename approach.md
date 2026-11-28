# Approach

## Problem understood

LedgerMatch reconciles payment notifications with settlement records and cumulative refund
information for a finance workflow. The main bugs were duplicate event postings, incorrect
refund classification, and settlement matching that did not normalize references or aggregate
settlement rows.

The browser feature adds exception investigation after reconciliation. A reviewer can expand
one non-matched payment and inspect the expected amount, settled amount, difference, status,
and individual settlement evidence.

## Codebase map

- `workflows.py` contains `net()`, `state()`, and `match()`.
- `product.py` parses the browser datasets and builds the reconciliation balances.
- `app.py` renders the POSTed form data and server-rendered result tables.
- `index.html` supplies the form and results placeholders.
- `style.css` styles the application and native exception details.
- `test_contract.py` contains the supplied contract tests plus the Bug 1 and Bug 2
  regressions and Bug 3 regressions added during implementation.
- `test_feature_investigation.py` verifies the settlement-evidence feature.

`product.evaluate()` receives event, settlement, and refund rows; it calculates balances and
passes settlement rows to `workflows.match()`. `app.render()` converts the returned balance
tables into HTML and calls `product.settlement_evidence()` for non-matched payments.

## Three bug fixes

### Duplicate payment events

`net(events)` received `(event_id, signed_amount_paise)` tuples but previously summed every
row, including copies of the same event ID. The implementation now keeps a `seen` set and
adds each integer paisa amount only for the first occurrence of an event ID. Distinct IDs
with equal amounts remain separate, and negative amounts reduce the integer total.

The associated fix was committed as `ab530ee` (`Fix: deduplicate payment events`).

### Refund categorization

`state(capture, refund)` previously treated any truthy refund as refunded. It now rejects
non-positive captures, negative refunds, and refunds greater than the capture. A zero refund
is `captured`, an equal refund is `refunded`, and a positive refund below the capture is
`partial`.

The associated fix was committed as `a0b6a02` (`Fix: validate refund states`).

### Settlement reconciliation

`match(ref, expected, rows)` previously looked for an exact `(ref, expected)` tuple and did
not normalize references or sum matching settlements. The implementation trims outer
whitespace, removes hyphens, ignores case, tracks whether at least one matching row exists,
and sums every matching integer paisa amount in one pass.

It returns `missing` before any aggregate comparison when no row matched. Equal, lower, and
greater aggregates return `matched`, `short`, and `excess`, respectively. Equal-amount
settlement lines remain separate rows in the summation.

The associated fix was committed as `97cc6f5`
(`Fix: aggregate normalized settlement matches`).

## Original feature

The Exception Investigation Details feature preserves the existing balance tuple contract and
adds `settlement_evidence(data, ref)` in `product.py`. Evidence uses the same trim,
hyphen-removal, and uppercase normalization used in reconciliation. It preserves line ID,
original reference, and integer amount independently and reports its aggregate plus whether
at least one matching row exists.

`app.py` renders native `<details>/<summary>` sections only for rows in the Follow-up
exceptions table. Each section shows expected, settled, difference, status, and matching
settlement evidence. A matching zero-value row is shown as evidence, while an absent reference
shows the missing-evidence message. The complete reconciliation table continues to include
matched payments, and matched payments do not appear in the exceptions-only list.

The feature commit was `a4cf34d` (`feature: add exception investigation details`).

## Testing strategy

The supplied contract tests, extended contract cases, scale cases, and dataset-driven
execution were preserved. Focused regressions cover duplicate IDs, distinct IDs with equal
amounts, signed `net()` values, all refund states, normalized settlement matching,
multiple/equal settlement rows, absent and zero-value matches, and short/excess totals.

Feature tests verify short and excess evidence, missing and present-zero evidence, reference
normalization, separate equal amounts, agreement with reconciliation totals, HTML escaping,
and matched-payment inclusion in the complete results.

The final rerun used `py -3 -m unittest discover -v` and reported 325 passing tests.
