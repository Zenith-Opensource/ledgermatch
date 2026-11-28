# Approach

## Problem understood

LedgerMatch helps a finance reviewer identify payments that still need follow-up. Repeated notifications must not inflate expected payments, separate settlement lines must all count, and refund states must reflect the cumulative amount. Money stays in integer paise. The Student Guide also requires a negative expected-minus-settled difference to be labelled `excess payout` in the interface.

The three workflow fixes were already committed in `5e1b1ca`. This continuation completes their regression coverage, corrects the payout presentation and documentation, and verifies the existing application. No original feature has been implemented.

## Codebase map

- `index.html` contains the form and result placeholders; `style.css` styles them.
- `app.py`: `Handler.do_GET()` displays the example; `Handler.do_POST()` reads submitted form values. `render()` parses CSV, enforces complete inputs of 1–200 rows, and renders escaped HTML or an input alert.
- `product.py`: `evaluate(data)` receives parsed CSV rows, calls `inputs.parse()` and `whole()`, rejects duplicate settlement line IDs and nonpositive captures, and prepares the three result tables.
- `workflows.py`: `net()`, `state()`, `normalized()` and `match()` implement the domain rules.
- `demo.py` reads the 6,000 synthetic records in `data.jsonl` and calls the workflows directly. The three supplied test modules also call workflows directly.

For example, `A,A-01,1000` travels from the notifications textarea through POST, CSV parsing, `evaluate()` and `net()`. The repeated A-01 is counted once. `match()` adds A's two distinct 500-paise settlements, so All payments shows A as matched at 1,000 paise and the follow-up list excludes it.

## Plan and decisions

1. Verify the real repository, branch and existing changes before editing. Preserve the preexisting eight-test workflow regression file.
2. Read the repository instructions and actual Student Guide; inspect the real `evaluate()` and `render()` APIs before writing application tests.
3. Retain the fixes for all three sections of [ISSUES.md](ISSUES.md): first-occurrence event deduplication, explicit refund comparisons, and normalized settlement aggregation with a separate presence flag.
4. Import `normalized()` from `workflows.py` in `product.py` instead of keeping a second implementation.
5. Translate workflow status `excess` to presentation label `excess payout` only when constructing product results. Keep the public `match()` return value and signed difference unchanged.
6. Add tests for existing behavior, then verify supplied files, the offline demo and the running application. Keep original feature work deferred as requested.

The existing payment order is preserved in both reconciliation tables. Priority sorting, Smart Exception Triage and an Investigation Dashboard are deferred; they are not silently added as part of regression work.

## Implementation summary

The existing fixes in `workflows.py` address the three assigned issues. The focused `product.py` changes share normalization and display `excess payout`. `test_workflows_regressions.py` contains eight workflow tests; `test_browser_regressions.py` adds ten product, HTML and local HTTP tests. Supplied tests and input data are unchanged.

## Verification

The starter was reconstructed from commit `0fc2a4f` in an isolated temporary directory and rerun: **300 tests, 56 passed, 244 assertion failures, no errors**. This is a reproduced baseline, not a claim about unrecorded intermediate runs.

| Check | Command | Observed result |
|---|---|---|
| Supplied suite | `python3 -m unittest -q test_contract test_extended_contract test_scale_contract` | 300 passed |
| Full discovery | `python3 -m unittest discover -v` | 318 passed in 0.025s: 300 supplied + 8 workflow + 10 application tests |
| Offline demo | `python3 demo.py` | Processed 2,000 net, 2,000 state and 2,000 match records |
| Protected files | `git diff 0fc2a4f -- test_contract.py test_extended_contract.py test_scale_contract.py data.jsonl` | No differences; bytes also compared with the starter |

Workflow regressions cover distinct IDs with equal amounts, repeated negative refunds, empty events, refund boundaries, normalized split settlements, present-zero versus absent settlements, and excess settlement totals. Application coverage checks default and normalized results, all-matched empty follow-up, existing order, displayed refund boundaries, actual CSV/input validation, escaped HTML, GET/POST behavior and rejected HTTP requests. These are automated application tests, separate from a visual browser smoke check.

## Running-browser smoke evidence

On 28 November 2026, the actual app was started with `python3 app.py --port 8876` and checked at `http://127.0.0.1:8876/` in the in-app browser. The following ten scenarios were submitted through the form and their resulting tables or alerts were observed. Each expected result matched the observed result. These checks are separate from the 318 automated tests.

Use the default payment notifications and refund review in the form. A stays matched at 1,000 paise using the duplicate A-01 notification and two distinct 500-paise settlement lines. For the first five scenarios, keep A's settlement rows and change or remove B's row:

| Scenario | Input change | Expected and observed result |
|---|---|---|
| Default short payout | B settles 900 | B: expected 1,000, settled 900, difference 100, `short`; A `captured`, B `partial` in refund review |
| Fully matched | B settles 1,000 | B: difference 0, `matched`; follow-up table empty with “No items to show.” |
| Excess payout | B settles 1,100 | B: difference -100, `excess payout` in both reconciliation tables |
| Present zero settlement | B settles 0 | B: difference 1,000, `short` |
| Missing settlement | Remove B's row; retain A's two rows | B: settled 0, difference 1,000, `missing` |
| Reference normalization | Events use ` a- `, `A`, `b-`; settlement references use `a-`, `A`, ` B- ` | A matched at 1,000; B short by 100 |
| Refund boundaries | Refunds -1, 0, 999, 1,000, 1,001 against capture 1,000 | `invalid`, `captured`, `partial`, `refunded`, `invalid` |
| Duplicate line IDs | `S-01,A,500` twice | “Check your input”: settlement line IDs must be unique |
| Invalid amount | `S-01,A,abc` | “Check your input”: Settlement lines, row 1, invalid integer amount |
| Blank settlement section | One space in Settlement lines | “Check your input”: enter 1 to 200 complete rows |

For refund boundaries, use references A–E in order. For normalization and validation, keep the other fields at their defaults. The native required textarea rule blocks a completely empty submission; whitespace was used to exercise the server's blank-input validation. No feature-priority ordering was tested or implemented.

## Remaining assignment work

The assignment is **incomplete** until one useful original feature is implemented and tested, demonstrated in the browser with a normal input and an edge case, and documented with reproducible evidence. Feature implementation and feature-specific tests remain pending. Existing PR #18 is open from this evaluation branch to `Zenith-Opensource/ledgermatch:main`; its description and status were left unchanged. Final PR submission and the viva remain pending; this non-feature continuation does not satisfy or replace those requirements.
