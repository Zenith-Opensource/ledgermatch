# My approach to LedgerMatch

I fixed the three workflows one at a time and ran the supplied tests after each change. I followed the order discussed in the implementation guide: understand the existing logic, record the baseline, fix each bug, then check the browser.

## 1. Prevent duplicate postings

The original `net()` added every notification, including retries. I used a `seen` set to track event IDs and added an amount only on the first occurrence of its ID. This also handles negative refund events.

I used IDs rather than amounts because two different events can have the same amount. A list could track IDs too, but a set gives average constant-time membership checks. The function takes average O(n) time and O(u) extra space for n events and u unique IDs.

## 2. Classify refunds correctly

The original `state()` treated every nonzero refund as a full refund. I replaced that check with explicit comparisons against the captured amount. For a positive capture:

- A negative refund or a refund above the capture is `invalid`.
- A zero refund is `captured`.
- A refund equal to the capture is `refunded`.
- A refund between zero and the capture is `partial`.

Checking invalid values first keeps the remaining conditions clear. This uses O(1) time and space.

## 3. Reconcile settlement records

The original `match()` searched for one exact reference-and-amount pair. I changed it to normalize references by removing hyphens, trimming surrounding whitespace and converting to uppercase, then sum every matching settlement row.

Separate settlement rows still count when their amounts are equal. I track whether a matching row exists separately from its total, so a zero-value settlement is distinguishable from a missing record. The total determines `matched`, `short` or `excess`; no matching row gives `missing`.

I kept `normalized()` in `workflows.py` and imported it into `product.py` so both layers use the same rules. The matching logic scans the rows once per payment. Amounts stay in integer paise.

## Recorded test evidence

I ran `python3 -m unittest discover -v` from the repository root.

| Stage | Passed | Failed |
|---|---:|---:|
| Starter baseline | 56 | 244 |
| After fixing `net()` | 141 | 159 |
| After fixing `state()` | 216 | 84 |
| After fixing `match()` | 300 | 0 |

The final recorded result was:

```text
Ran 300 tests in 0.004s

OK
```

All 300 supplied tests passed.

## Six manual browser checks

I launched the app with `python3 app.py` and checked it at `http://127.0.0.1:8765`. Payment A had a duplicate notification and two separate settlements of 500 paise. It correctly matched at 1000 paise. B's expected amount was 1000 paise; difference means expected minus settled.

| Case | Observed result |
|---|---|
| B settles 900 | `short`, difference 100 |
| B settles 1000 | `matched`; no follow-up exceptions |
| B settles 1100 | `excess`, difference -100 |
| B has a settlement row of 0 | `short`, difference 1000 |
| B has no settlement row | `missing`, difference 1000 |
| References include ` a- `, `A` and `b-` | A matched; B short by 100 after normalization |

All six cases passed manually. The default refund review also showed A as `captured` and B as `partial`.


