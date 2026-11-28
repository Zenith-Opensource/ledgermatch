 # Approach

## Problem understood
LedgerMatch should help the finance team compare payment events with settlement lines. Repeated event IDs must count once, refunds need clear states, and settlement references must match despite case, hyphens, or surrounding spaces.

## Codebase map
- `app.py` serves the browser page and passes submitted input to `product.evaluate`.
- `product.py` parses the three input tables, calculates balances, and builds the result tables.
- `workflows.py` contains the net payment, refund state, and settlement matching functions.
- `inputs.py` validates and converts submitted values.
- `index.html` and `style.css` provide the browser interface.
- `test_contract.py`, `test_extended_contract.py`, and `test_scale_contract.py` contain supplied tests.
- `test_workflows_student.py` contains added regression tests.

The browser sends form data to `app.py`. The app parses it and calls `product.evaluate`, which uses `workflows.py` to calculate results before rendering the tables.

## Plan
I updated each workflow in `workflows.py`: track event IDs to ignore duplicates, check refund boundaries before assigning a state, and normalize settlement references before comparing and summing rows. I added regression tests for duplicate events, refund boundaries, and settlement match outcomes.

## Implementation summary
- Duplicate event handling: `workflows.py`
- Refund classification: `workflows.py`
- Settlement matching: `workflows.py`
- Browser result preparation: `product.py`
- Regression coverage: `test_workflows_student.py`

## Verification
- `py -3 -m unittest -v test_workflows_student` — 5 tests passed.
- `py -3 -m unittest -v test_contract test_extended_contract test_scale_contract test_workflows_student` — 305 tests passed.
- Browser check: the example showed payment A as matched and payment B as short, with captured and partial refund states.