# Approach

## Problem understood

LedgerMatch helps a finance reviewer decide which payments need follow-up and explain why. Repeated notifications must not inflate expected payments, separate settlement lines must all count, and refund states must reflect the cumulative refund. All amounts use integer paise. A negative expected-minus-settled difference is displayed as `excess payout`.

## Codebase map

`index.html` contains the form and result layout; `style.css` controls its appearance. `app.py` receives form submissions in `Handler.do_POST()`, parses CSV and renders escaped HTML in `render()`. It accepts 1–200 complete rows per input section and shows validation alerts. `product.evaluate()` calls `inputs.parse()` and `whole()`, rejects duplicate settlement IDs and nonpositive captures, and constructs the result tables. `workflows.py` implements `net()`, `state()`, `normalized()` and `match()`.

For example, `A,A-01,1000` travels from the notifications textarea through POST, CSV parsing, `evaluate()` and `net()`. A repeated A-01 counts once. `match()` adds A's two distinct 500-paise settlement lines, so A is matched at 1,000 paise and excluded from follow-up. The investigation view explains the same result.

## Workflow decisions

The three fixes in commit `5e1b1ca` address the sections of [ISSUES.md](ISSUES.md): deduplicate by event ID, compare cumulative refunds explicitly, and sum settlements after reference normalization. A separate presence flag distinguishes no settlement row from a real zero-value row. `product.py` imports the shared normalization helper and translates `excess` to `excess payout` for display; the public `workflows.match()` contract remains unchanged.

## Original features

### Smart Exception Triage

A reviewer needs to know which discrepancy to investigate first. Follow-up exceptions are sorted by the absolute difference, largest first. The signed difference remains visible: a shortage of 100 and an excess of -300 retain their direction. Stable sorting preserves input order for equal priorities. All payments keeps its original input order, including matched records. An empty exceptions list remains a valid result.

### Payment Investigation Dashboard

A reviewer can select a payment and see expected amount, settled amount, signed difference, status and a readable explanation from `product.explain_payment(row)`. Matched payments are also selectable. A present zero settlement and a missing settlement have different explanations even if their displayed totals coincide. The default is the first row in All payments. The dropdown uses the canonical references from that table; an unavailable selection safely falls back to the first payment.

The interface keeps CSV entry and Python calculations, with clearer input guidance, result summaries and status styling. The code uses small functions, direct conditions and the standard library so the behavior is easy to trace.

## Reproduce the feature demo

Run `python3 app.py` and open `http://127.0.0.1:8765/`. Enter:

Payment notifications:
```csv
A,A-01,1000
A,A-01,1000
B,B-01,1000
C,C-01,1000
D,D-01,700
```

Settlement lines:
```csv
S-01,A,500
S-02,A,500
S-03,B,900
S-04,C,1300
```

Refund review:
```csv
A,1000,0
B,1000,200
```

Expected follow-up order is D, C, B: D is missing 700 paise, C has an excess payout of 300 paise (difference -300), and B is short by 100 paise. All payments remains A, B, C, D, with A matched at 1,000. Select B, C, D and A in turn to inspect each explanation.

For boundaries, make B and C both differ by 100 and confirm their input order is retained. Set B's expected amount to zero and compare a present zero-value settlement with no B settlement row, keeping another valid settlement row. Make every payment matched and confirm an empty follow-up list and a usable investigation view. Change the inputs so the selected payment disappears and verify safe selection fallback.

## Verification

The starter was reconstructed from `0fc2a4f` in an isolated directory: **300 tests, 56 passed, 244 assertion failures, no errors**. No unrecorded intermediate results are claimed. The earlier non-feature check passed 318 tests: 300 supplied, eight workflow and ten application regressions. Ten running-browser scenarios also checked the original workflow and validation behavior before the new features were added.

**Final feature run (28 November 2026): 328 tests passed in 0.029s, with no failures or errors: 300 supplied + 8 workflow + 10 application/HTTP + 10 feature tests.**

The updated running browser was verified at `http://127.0.0.1:8876/` using `python3 app.py --port 8876`. The demo produced follow-up order D, C, B while All payments remained A, B, C, D. Selecting A, B, C and D showed the correct matched, short, excess payout and missing explanations and amounts. A missing settlement against expected zero stayed missing, including its explanation. Equal absolute differences retained input order, and all-matched inputs produced an empty follow-up list with a working investigation view. Selection submissions preserved the entered CSV data. The refreshed page was also visually inspected.

Commands for the final checks:
```bash
python3 -m unittest -q test_contract test_extended_contract test_scale_contract
python3 -m unittest discover -v
python3 demo.py
git diff 0fc2a4f -- test_contract.py test_extended_contract.py test_scale_contract.py data.jsonl
```

The supplied suite has been verified at 300 passing tests. The protected files are byte-for-byte unchanged from the starter. `demo.py` processes all 6,000 synthetic records: 2,000 net, 2,000 state and 2,000 match operations. Tests cover workflow boundaries, actual CSV validation, escaped HTML, HTTP behavior and the features' priority, explanations and selection behavior. The final counts and running-browser feature evidence are recorded above.

## Submission status

Both original features are part of this contribution. Existing PR #18 targets `Zenith-Opensource/ledgermatch:main` from the evaluation branch. This document does not claim that the PR has been submitted for final evaluation, merged or that the viva has been completed.
