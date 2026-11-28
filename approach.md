# Approach

## Problem understood
In your own words, describe the user problem and the behavior that needs to change.
Isha ek campus shop ki finance reviewer hai. Din ke end mein uske paas do cheezein hoti hain: customer payments ke messages, aur bank ka payout statement. Use dekhna hai ki kaunsa payment poora nahi aaya.

Dikkat yeh hai:

Ek hi payment ka message do baar aa gaya (retry ki wajah se). Agar dono ginoge to sales double ho jayegi. Isliye event ID dekho. Same ID matlab same payment, sirf ek baar gino.
Payout mein do alag transfers hain, 500 aur 500. Dono ka amount same hai, par ye alag paise hain, to dono gino. Yahan event ID nahi, row ki apni pehchaan hoti hai.

Example:

Payment A: 1000 paise expected, 500 + 500 aaye. Matched.
Payment B: 1000 expected, sirf 900 aaye. 100 paise short. Yahi exception hai, sirf B list mein dikhega.

Teen bugs jo tumhe fix karne hain (starter code mein jaanbujhkar galat hain):

Duplicate event: same event ID ko do baar gin raha hai (2000 de raha hai, 1000 hona chahiye).
Refund status: 0 refund = captured, thoda = partial, poora = refunded, negative ya capture se zyada = invalid.
Reconciliation: references ko match karte waqt space, hyphen aur capital/small letters ignore karo (tx-3 aur TX3 same hain). Phir missing, matched, short ya excess batao.

## Codebase map
List the files or modules you inspected and explain how data moves through the application.
File	Role
workflows.py	Core business logic — 3 pure functions: net, state, match
inputs.py	Input parsing helpers — parse, whole, yes or no
product.py	Orchestration — pipes CSV rows through inputs.parse → workflows.* → result tables
app.py	stdlib HTTP server — renders form + results using index.html template
index.html / style.css	UI shell + styles
data.jsonl	6,000-line JSONL fixture file for bulk testing
demo.py	CLI runner — reads data.json, calls workflows functions directly
test_contract.py	60 unit est cases (20 per function)
test_extended_contract.py	99 parametric cases covering dup IDs, normalisation, edge refunds
test_scale_contract.py	Scale/stress tests via data.jsonl
ISSUES.md	Specifies the 3 bugs + browser acceptance criteria


 now moving to how data flows:





1. User Input (index.html via Browser):

Browser mein 3 alag textareas hote hain jahan CSV format mein data daala jaata hai:
events: Payment notifications (Payment reference, event ID, amount)
settled: Bank settlement lines (Line ID, payment reference, settled amount)
refunds: Refund tracking (Payment reference, capture amount, cumulative refund)
User form submit karta hai (HTTP POST request jaati hai).

2. Request Handling (app.py):

app.py request receive karta hai aur check karta hai ki body 64 KB se badi na ho.
parse_qs se form ka raw text nikalta hai aur render(values) function ko call karta hai.
Har textarea ke text ko csv.reader se rows (list of strings) mein todkar datasets dict banata hai.

3. Parsing aur Validation (product.py & inputs.py):

product.py ka evaluate(datasets) function call hota hai.
Yeh inputs.parse() ke zariye har row ke data-type validate karta hai:
Event/Settled rows mein amount ko int mein convert karta hai.
Refund capture ko whole (non-negative number) check karta hai.
Duplicate settlement line IDs pakad kar error throw karta hai.

4. Business Logic Execution (workflows.py):

Ab core logic function call hote hain:
workflows.net(): Har payment reference ke saare notifications leta hai aur expected amount calculate karta hai. (Bug: Yeh abhi duplicate event IDs ko filter nahi kar raha).
Bank Total Sum: Us payment ref ke saare bank settlement lines ko jodkar dekhta hai actual kitna paisa aaya.
workflows.match(): Expected amount aur actual bank payout ko compare karta hai aur status deta hai: matched, short, excess, ya missing. (Bug: References ko normalise nahi kar raha jaise tx-3 vs TX3).
workflows.state(): Refund amount ko dekhkar batata hai ki payment captured, partial, refunded, ya invalid hai. (Bug: Abhi sirf 2 states return karta hai).

5. HTML Generation aur Display (app.py & index.html):

product.py 3 tables return karta hai:
Follow-up exceptions (sirf wo jinka match fail hua)
All payments (poora ledger)
Refund review
app.py in tables ko HTML table tags mein convert karke index.html mein insert karta hai aur browser ko bhej deta hai.


## Plan

### Implementation Steps

#### Step 1: Prevent Duplicate Postings in `net(events)`
- **Goal:** Sum only the first occurrence of each unique `event_id` to prevent double-counting due to network retries.
- **Action:**
  - Create a `seen = set()` to record processed event IDs.
  - Traverse `(event_id, amount)` tuples. If `event_id` is not in `seen`, add `amount` to total and add `event_id` to `seen`.
  - Return the final total integer paise.
- **Why this approach:** Using a `set` provides O(1) constant-time lookup, keeping execution fast even across large event logs.
- **Alternatives considered:**
  - *Sorting first:* Sorting by `event_id` takes O(N log N) and rearranges original order. Rejected for performance and simplicity reasons.
  - *List lookup (`if id in seen_list`):* Checking membership in a list takes O(N) time per item, leading to O(N^2) slowdown.

#### Step 2: Classify Refund States in `state(capture, refund)`
- **Goal:** Accurately classify refund lifecycles and detect invalid amounts.
- **Action:**
  - Implement validation: if `refund < 0` or `refund > capture` or `capture <= 0`, return `"invalid"`.
  - If `refund == 0`, return `"captured"`.
  - If `refund == capture`, return `"refunded"`.
  - If `0 < refund < capture`, return `"partial"`.
- **Why this approach:** A clean `if-elif-else` ladder explicitly handles all edge cases and boundary conditions (zero, intermediate, exact match, negative, overflow).
- **Alternatives considered:**
  - *Nested ternary operator:* Hard to read and error-prone when debugging boundary conditions.

#### Step 3: Reconcile Settlement Records in `match(ref, expected, rows)`
- **Goal:** Match payment references flexibly across formats and aggregate multiple settlement rows.
- **Action:**
  - Normalize reference strings by removing outer spaces (`.strip()`), dashes (`.replace('-', '')`), and converting to uppercase (`.upper()`).
  - Filter settlement rows matching the normalized reference.
  - If no settlement records exist for this reference, return `"missing"`.
  - Calculate `total_settled = sum(amount)` across all matching settlement rows.
  - Compare `total_settled` against `expected`:
    - Equal -> `"matched"`
    - Less than -> `"short"`
    - Greater than -> `"excess"`
- **Why this approach:** Separates string cleanup from numeric reconciliation, supporting partial settlements (e.g., two 500 paise transfers for a 1000 paise bill).
- **Alternatives considered:**
  - *Regular expressions (`re` module):* Unnecessary overhead; standard string methods are faster and simpler.
  - *Single-row matching:* Fails when a merchant receives settlements in multiple installments.

#### Step 4: Verification and Regression Testing
1. Run test suites (`test_contract.py` and `test_extended_contract.py`).
2. Trace samples through `demo.py` and inspect edge outputs.
3. Test in the browser interface to verify visual table updates.


## Implementation summary

| Commit | File(s) | Change & Purpose |
|---|---|---|
| `d2fdd83` | `approach.md`, `challenges.md` | Documented codebase map, data flow, implementation plan, and 7 challenges. |
| `84b9abb` | `workflows.py`, `test_regression.py` | Fixed `net()` duplicate event counting using `seen = set()` + added empty/negative refund regression tests. |
| `db459f7` | `workflows.py`, `test_regression.py` | Fixed `state()` to handle `invalid` (`capture <= 0`, `refund < 0`, `refund > capture`), `captured`, `refunded`, and `partial` + added boundary tests. |
| `377c560`, `4ba22f8` | `workflows.py`, `test_regression.py` | Fixed `match()` to normalize references (`strip`, remove `-`, `upper`), sum multiple settlement rows, and return `missing`/`matched`/`short`/`excess` + added split-settlement regression test. |
| `345ab9b` | `product.py`, `app.py`, `style.css`, `test_regression.py` | Added original browser feature: **Summary** table (total payments, matched, exceptions, expected, settled, net difference) and color-coded status badges in HTML/CSS + normal and boundary tests. |

### How the pieces fit together
- `app.py` parses CSV form inputs from `index.html` and passes them to `product.evaluate()`.
- `product.evaluate()` validates rows with `inputs.parse()`, calls `workflows.net()`, `workflows.match()`, and `workflows.state()`, and builds 4 tables starting with `Summary`.
- `app.py` wraps status values (`matched`, `short`, `excess`, `missing`, `captured`, `partial`, `refunded`, `invalid`) in `<span class="badge badge-...">` styled by `style.css`.

## Verification

### Commands run & observed results
1. **Baseline (before fixes):**
   - `python3 -m unittest discover -v` → `Ran 300 tests in 0.017s — FAILED (failures=244)` (56 passing, 244 failing).
2. **After all fixes + original feature:**
   - `python3 -m unittest discover -v` → `Ran 305 tests in 0.002s — OK` (300 supplied tests + 5 new regression tests in `test_regression.py`).
3. **Offline bulk demo:**
   - `python3 demo.py` → `Processed: {'net': 2000, 'state': 2000, 'match': 2000}` (6,000 JSONL cases).
4. **Browser app verification:**
   - `app.render({})` verified `Summary` table and `badge-matched` / `badge-short` HTML output (`HTML render OK`).
   - Normal case (`A,A-1,1000` + `B,B-1,500` settled `1000` and `400`) → `Summary` shows `(2, 1, 1, 1500, 1400, 100)`.
   - Boundary case (`C,C-1,750` with no matching settlement) → `Summary` shows `(1, 0, 1, 750, 0, 750)` and `missing` badge.
