# LedgerMatch

LedgerMatch helps a campus-shop finance reviewer reconcile payment notifications, refunds and settlement lines. It counts repeated event IDs once, keeps distinct payout lines and shows the balances that need follow-up. All amounts are integer paise.

## Run locally

Use Python 3.9 or newer; no third-party packages are needed.

```bash
python3 app.py
```

Open `http://127.0.0.1:8765/`. If the port is busy, use `python3 app.py --port 8766`. On Windows, use `py -3` instead of `python3`. Edit the CSV fields and run the example again; the inputs remain editable after submission.

## Workflows

- **Net payments:** count the first occurrence of each event ID, including signed refund events.
- **Refund review:** classify cumulative refunds as captured, partial, refunded or invalid.
- **Settlement reconciliation:** ignore reference case, hyphens and outer whitespace, then sum all matching settlement rows. The interface shows missing, matched, short or excess payout with expected, settled and signed difference totals.

A present zero-value settlement is distinct from no settlement row. Each input section accepts 1–200 complete rows; settlement line IDs must be unique and refund captures positive. Validation errors appear on the page.

## Original features

**Smart Exception Triage** lists follow-up exceptions by largest absolute difference first. Equal priorities retain input order; the complete All payments table keeps its original order.

**Payment Investigation Dashboard** lets the reviewer select any current payment and see its totals, status and a readable explanation. It starts with the first row in All payments and safely falls back to that row when edited inputs remove a selection.

The default example has A matched at 1,000 paise and B short by 100. For a larger demonstration with missing, excess and short results, use the exact inputs and boundary examples in [approach.md](approach.md).

## Verify

```bash
python3 -m unittest discover -v
python3 demo.py
```

The supplied 300 tests are intact; the reproduced starter baseline is 56 passing and 244 failing. The corrected workflows pass all 300 supplied tests, and the demo processes 6,000 records. Added workflow, application and feature checks and the latest observed results are documented in [approach.md](approach.md).

See [challenges.md](challenges.md), [optimizations.md](optimizations.md) and [ai-usage.md](ai-usage.md) for decisions, trade-offs and assistance. The original assignment instructions remain in [STUDENT-START.md](STUDENT-START.md), [ISSUES.md](ISSUES.md) and [CONTRIBUTING.md](CONTRIBUTING.md). A local browser demo is sufficient; final evaluation and viva are separate from running this project.
