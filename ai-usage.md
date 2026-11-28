# AI Tool Use

## Tools Used

- **AI Assistant:** Google Antigravity (powered by Gemini 3.8 Flash).
- **Primary Roles:** Contract specification analysis, edge-case discovery, regression test formulation, and code verification.

## Parts of the Work Assisted

1. **Specification & Issue Analysis:**
   - Analyzed [ISSUES.md](ISSUES.md) and contract test suites (`test_contract.py`, `test_extended_contract.py`, `test_scale_contract.py`) to extract exact expected behaviors for `net()`, `state()`, and `match()`.
   - Identified the root cause of the initial 244 test failures across the baseline.

2. **Workflow Bug Fixes:**
   - *Bug 1 (`net`):* Formulated the first-occurrence deduplication approach preserving negative refund payloads.
   - *Bug 2 (`state`):* Designed the 4-way range-checking logic to avoid Python truthiness misclassifications.
   - *Bug 3 (`match`):* Formulated reference normalization (`.strip().replace('-', '').upper()`) and multi-row summation.

3. **Visual Investigation Studio Architecture:**
   - Brainstormed and designed the architecture for the Visual Investigation Studio:
     - Payment-reference selector dropdown populated from live application data.
     - Financial summary metrics (captured, refunds, expected net, settled, difference).
     - Chronological event timeline explicitly highlighting ignored duplicates.
     - Deterministic explanation generation.
   - Structured the integration with `app.py` and `index.html` using `form="ledger-form"` to ensure dropdown selection seamlessly preserves textarea inputs.

4. **Regression Test Design:**
   - Drafted `test_investigation.py` with 11 focused test cases covering all required contract edge cases (matched, short, excess, missing, duplicate event IDs, two distinct settlement rows with identical amounts, empty data, unknown references, zero-value settlements, and reference normalization).

## What Was Accepted vs Changed

- **Accepted:**
  - The core algorithms for `net()`, `state()`, and `match()` were accepted and directly verified against the test suites.
  - The architecture of separating `investigate()` (data calculation) from `render_investigation_studio()` (HTML rendering) in `product.py` was accepted for clean separation of concerns.
- **Changed / Refined:**
  - In `_as_rows()`, an initial attempt to validate types using `isinstance(val, whole)` caused a `TypeError` because `whole` is a custom conversion function, not a type. Refined the helper to check `isinstance(first[-1], int)` to accurately detect pre-parsed integer data.
  - Ensured the dropdown selector in HTML gracefully supports both JavaScript (`onchange="submit()"`) and non-JavaScript environments (`<noscript><button>Inspect</button></noscript>`).

## Verification

- **Automated Testing:** All code was verified locally using Python's standard unittest runner:
  - Targeted tests run after each workflow change.
  - Full suite (`python -m unittest`) run repeatedly, achieving **314 passing tests (0 failures, 0 errors)**.
- **Offline Batch Verification:** Executed `python demo.py` verifying all 6,000 cases in `data.jsonl`.
- **Browser Execution:** Verified `app.py` running locally on port 8765, validating that the Visual Investigation Studio renders accurately in the browser.
- **Code Inspection:** Inspected `git diff` to ensure no unrelated files were touched and all changes remained minimal, readable, and focused.
