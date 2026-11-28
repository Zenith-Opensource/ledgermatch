# Approach

## Problem understood

LedgerMatch is a reconciliation system for campus shop transactions that ingests payment gateway event notifications, settlement payout lines, and refund records. The financial operations team must identify which balances agree and investigate discrepancies resulting from:
1. **Duplicate webhook notifications:** Payment gateways occasionally transmit duplicate event notifications for a single transaction.
2. **Partial and invalid refunds:** Transactions undergo partial refunds, full reversals, or contain invalid entries (negative refund values or refunds exceeding the original captured amount).
3. **Inconsistent settlement references:** Payout records from bank/acquirer settlement files format references inconsistently (varying uppercase/lowercase, hyphens, and whitespace), and multiple payout lines can contribute to a single payment reference.

The starter repository had failing implementations for all three core financial workflows. Furthermore, reviewers lacked an interactive, forensic tool to inspect why a specific payment reference resulted in an exception.

We resolved all three core workflow bugs according to contract specifications and built the **Visual Investigation Studio**, an integrated review tool featuring a payment-reference selector, financial summary, chronological event sequence, and deterministic reconciliation explanation.

## Codebase map

The application follows a clean separation of concerns:
- **`workflows.py`**: The pure financial logic engine containing `net()` (event deduplication and net balance), `state()` (refund classification), and `match()` (settlement reconciliation).
- **`inputs.py`**: Strict validation and parsing utilities (`parse`, `whole`, `yesno`) that enforce schema types on raw tabular CSV data.
- **`product.py`**: Business and presentation orchestration (`evaluate`, `investigate`, `render_investigation_studio`), field schemas, and reference normalization (`normalized`).
- **`app.py`**: Lightweight HTTP server (`HTTPServer`, `render`) handling browser requests, parsing multipart/urlencoded inputs, and rendering HTML templates.
- **`index.html` & `style.css`**: Semantic HTML5 template and clean, responsive stylesheet.
- **`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`**: The official contract test suites.
- **`test_investigation.py`**: Regression test module created specifically for the Visual Investigation Studio.
- **`demo.py` & `data.jsonl`**: Offline batch verification harness executing 6,000 transaction scenarios.

Data moves from user form submissions in `app.py` through `inputs.parse()` to `product.evaluate()` and `product.investigate()`, which delegate to `workflows.py` before assembling HTML sections rendered into `index.html`.

## Plan

1. **Baseline & Bug Isolation:**
   - Execute full test suite to establish the baseline (56 passing, 244 failing out of 300 tests).
   - Trace each bug using targeted test cases (`test_net_01`, `test_state_01`, `test_match_01`).
2. **Step-by-Step Fixes with Regression Coverage:**
   - **Bug 1 (`net`):** Track processed event IDs using a set to count only the first occurrence while preserving signed paise amounts. Add boundary regression test.
   - **Bug 2 (`state`):** Implement 4-way classification (`captured`, `partial`, `refunded`, `invalid`) with strict out-of-bounds checks. Add boundary regression test.
   - **Bug 3 (`match`):** Normalize references (strip whitespace, hyphens, and case-fold), sum all distinct matching settlement lines without deduplicating equal amounts, and classify (`matched`, `short`, `excess`, `missing`). Add regression test.
3. **Visual Investigation Studio Implementation:**
   - Create `investigate(data, target_ref)` in `product.py` to calculate captured paise, refunds, net expected, settled total, difference, chronological event sequence, and deterministic explanation.
   - Create `render_investigation_studio(data, target_ref)` in `product.py` to generate the interactive UI.
   - Connect `app.py` and `index.html` via form identifier `ledger-form` so dropdown selection seamlessly preserves textarea inputs.
   - Add clean CSS badges, metric cards, and responsive styling in `style.css`.
4. **Verification & Testing:**
   - Implement `test_investigation.py` covering all 8 required cases plus edge cases.
   - Run the complete 314-test suite and offline `demo.py`.

## Implementation summary

- **`workflows.py`**:
  - `net(events)`: Single-pass iteration tracking `seen = set()`. Only the first occurrence of each event ID is added to the running sum.
  - `state(capture, refund)`: Validates `refund < 0 or refund > capture` to return `"invalid"`, checks `refund == 0` (`"captured"`), `refund == capture` (`"refunded"`), else `"partial"`.
  - `match(ref, expected, rows)`: Normalizes target reference and settlement row references via `.strip().replace('-', '').upper()`. Returns `"missing"` if no matching rows exist; otherwise compares `sum(matching)` against `expected` to return `"matched"`, `"short"`, or `"excess"`.
- **`product.py`**:
  - `investigate(data, target_ref)`: Filters events and settlement lines for the normalized target reference, builds the chronological timeline (explicitly flagging ignored duplicates), computes summary metrics, and generates deterministic analysis text.
  - `render_investigation_studio(data, target_ref)`: Produces HTML with a `<select>` dropdown connected to `ledger-form`, responsive metric cards, status badge, explanation box, and event sequence list.
- **`app.py` & `index.html`**:
  - Added `id="ledger-form"` to `<form>` in `index.html`.
  - In `app.render()`, extracts `values.get('investigate_ref')`, runs `render_investigation_studio()`, and prepends the studio card to the results article.
- **`style.css`**:
  - Added clean styles for `.studio-section`, `.summary-grid`, `.summary-card`, `.explanation-box`, and timeline status badges.
- **`test_investigation.py`**:
  - 11 comprehensive tests validating all required scenarios.

## Verification

1. **Unit Test Suite:**
   ```powershell
   python -m unittest
   Ran 314 tests in 0.010s
   OK
   ```
   - 303 original and workflow contract tests: 303 passed (0 failures, 0 errors).
   - 11 Visual Investigation Studio tests: 11 passed (0 failures, 0 errors).
2. **Batch Demo:**
   ```powershell
   python demo.py
   Processed: {'net': 2000, 'state': 2000, 'match': 2000}
   ```
   All 6,000 scenarios in `data.jsonl` processed cleanly.
3. **Interactive Browser Verification:**
   - Server launched with `python app.py` on `http://127.0.0.1:8765`.
   - Verified dropdown switching between payments, real-time recalculation of summary cards, and timeline inspection.
