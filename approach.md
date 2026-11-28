# Approach

## Existing project architecture
LedgerMatch is a small Python application with no database or external web framework.

- `workflows.py` contains the three core functions: `net`, `state`, and `match`.
- `inputs.py` parses typed CSV-style values and validates capture/refund values.
- `product.py` converts the browser inputs into workflow calls and creates dashboard tables.
- `app.py` is a standard-library HTTP server. It reads POST form values, calls `evaluate`, and renders HTML.
- `index.html` and `style.css` provide the existing browser interface and now form the dashboard.
- `test_contract.py`, `test_extended_contract.py`, and `test_scale_contract.py` are the supplied test suites.
- `data.jsonl` is used by the optional `demo.py` script.

The browser sends the three text areas to `app.py`. The server parses CSV rows, passes them to `product.evaluate`, then renders the returned tables in HTML. JavaScript is not used.

## Three bugs and root causes

### Duplicate payment events
`net` previously summed every tuple, so repeated event notifications were counted repeatedly. The minimal fix records event IDs in a `set` and adds the amount only for the first occurrence. This counts different IDs independently and preserves positive and negative signed amounts.

### Refund classification
`state` only checked truthiness of the refund and therefore classified partial, invalid, and captured refunds incorrectly. The fix checks the boundaries in order: negative or greater than capture is invalid, zero is captured, equal to capture is refunded, and values strictly between are partial.

### Settlement reconciliation
`match` compared raw references and looked for exact `(reference, expected)` tuples. The fix normalizes each reference by trimming whitespace, removing hyphens, and changing it to uppercase. It then sums every matching settlement row, detects whether at least one row exists (including a zero row), and compares the total with the expected amount.

## Original feature: Payment Follow-up Notes
The existing server stores notes in `followup_notes.json`, keeping the project simple and local. Users can add a note for a valid payment reference, view notes, edit note text, and set the status to Pending, Investigating, or Resolved. Empty notes, invalid references, and invalid statuses are rejected with visible messages.

## Dashboard integration
`product.evaluate` now supplies overview totals, payment-event duplicate details, refund states, reconciliation rows, and exceptions. `app.py` renders these results instead of calculating dashboard values in the browser. Only `app.py` and `product.py` call or expose Python backend results.

## Verification
The original baseline was 300 tests: 56 passing and 244 failing. After the fixes:

- `python3 -m unittest discover -v`: 300 tests passed.
- `python3 -m unittest -v test_contract`: 60 tests passed.
- `python3 -m unittest -v test_extended_contract`: 90 tests passed.
- `python3 -m unittest -v test_scale_contract`: 150 tests passed.

The browser/backend scenario was also checked: Payment A had net 1000 and matched 500 + 500 paise; Payment B had 1000 expected and 900 settled, producing short by 100 paise. Changing B to 1000 produced matched; changing it to 1100 produced excess by 100 paise.
