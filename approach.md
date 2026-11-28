# Approach

## Problem understood

LedgerMatch helps identify payment settlement differences in a campus shop ledger.

The original workflow logic did not correctly handle duplicate payment events, refund states, or settlement matching. The goal was to correct these behaviors so that the application can identify payments that need follow-up while keeping correctly settled payments visible.

## Codebase map

Files inspected:

- `workflows.py` – Contains the `net()`, `state()`, and `match()` functions that process payment events, refunds, and settlement matching.
- `product.py` – Parses the input datasets, calls the workflow functions, and prepares the output tables.
- `inputs.py` – Provides the input parsing functions used by `product.py`.
- `app.py` – Runs the local web server and handles browser form submissions.
- `index.html` – Provides the application page structure.
- `style.css` – Provides the application styling.
- `demo.py` – Runs example workflow operations.
- Test files – Used to verify the expected workflow behavior.

Data flow:

`index.html → app.py → product.py → inputs.py and workflows.py → results displayed in the browser`

## Plan

1. Correct `net()` so that each unique event ID is counted only once.
2. Correct `state()` to classify captured, partial, refunded, and invalid refund states.
3. Correct `match()` to normalize payment references, add matching settlement rows, and classify missing, matched, short, and excess settlements.
4. Verify the boundary case where a matching settlement row exists with a zero amount.
5. Run the provided test suite and demo.
6. Run the web application and verify the required campus shop scenario.

The workflow functions were kept separate so that each responsibility could be tested independently.

## Implementation summary

Changes were made in `workflows.py`:

- `net()` now ignores duplicate event IDs while counting distinct events separately.
- `state()` now validates capture and refund amounts and returns the appropriate refund state.
- `match()` now normalizes references and sums matching settlement rows. It uses a separate `found` flag to distinguish a missing payment from an existing zero-value settlement.

`product.py` connects these workflow functions to the application and generates the three result tables.

## Verification

Commands run:

- `python3 -m unittest discover -v`
  - Result: 300 tests passed.
- `python3 demo.py`
  - Result: `Processed: {'net': 2000, 'state': 2000, 'match': 2000}`
- Direct `match()` boundary checks:
  - Existing zero-value settlement returned `matched`.
  - No matching settlement returned `missing`.
  - Result: `match boundary checks passed`.
- `python3 app.py`
  - Result: Local web application opened successfully at `http://127.0.0.1:8765`.

The browser scenario was verified:

- Payment A: 1000 expected, 1000 settled, matched.
- Payment B: 1000 expected, 900 settled, short by 100 paise.
- Refund review: A captured and B partial.

The Follow-up exceptions table displayed only Payment B, while All payments displayed both A and B.

## Original Feature: Follow-up Notes

I added a follow-up notes feature to LedgerMatch.

Users can enter a payment reference and a note explaining why that payment needs further attention. The note is displayed alongside the corresponding payment in both the All payments and Follow-up exceptions tables.

The feature also validates the input:
- Duplicate notes for the same payment are rejected.
- Notes referencing unknown payments are rejected.
- Payment references are normalized before matching.

I added three regression tests in `test_feature.py` to verify that notes appear correctly and invalid notes are rejected.