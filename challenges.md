# Challenges

A truthful account of the obstacles I faced across the full journey — from forking the repo to opening the final pull request.

---

## Challenge 1: Multi-file Python architecture — figuring out which file does what

- **What happened?**
  This was my first time working with a project that has separate files connected through `import` statements. I saw `app.py`, `product.py`, `inputs.py`, `workflows.py`, `demo.py` and three test files. I had no idea where to start reading or where the actual bug lives. In college I had only written single-file scripts.

- **What did you try first, and what did you observe?**
  I started reading `app.py` line by line. It had unfamiliar stdlib modules — `BaseHTTPRequestHandler`, `parse_qs`, `string.Template` — which I had never used. I spent time trying to understand the HTTP handler before realising that the bugs are not even in that file.

- **How did you find the cause?**
  I followed the `import` chain methodically:
  - `app.py` → imports `TITLE, PROMPT, FIELDS, evaluate` from `product.py`
  - `product.py` → imports `net, state, match` from `workflows.py` and `parse, whole` from `inputs.py`
  - `workflows.py` → no imports (pure logic, the actual bug location)

  Drawing this dependency chain on paper made the architecture click. All three bugs live in `workflows.py` (8 lines of code). Everything else is input parsing, validation, and presentation.

- **What change resolved it?**
  No code change — the resolution was building a mental map. I documented every file's role in `approach.md` before writing a single line of fix code.

- **What would you do differently next time?**
  Always start with `grep -n "^from\|^import" *.py` to see all import relationships first. Then trace from the entry point (`app.py` / `demo.py`) inward.

---

## Challenge 2: Understanding the data shape flowing through `net()` — tuples inside lists

- **What happened?**
  The `net(events)` function receives input like `[("A-01", 1000), ("A-01", 1000), ("B-01", -50)]`. Coming from basic Python, I initially thought it was a simple list of numbers. I did not realise each element is a **tuple** where index 0 is the event ID (string) and index 1 is the signed amount (integer in paise).

- **What did you try first, and what did you observe?**
  The starter code was `sum(amount for key, amount in events)` which destructures each tuple into `key` and `amount`. I understood the summing part, but I did not understand *why* `key` existed or what role it plays. When I ran `test_extended_contract.py`, the test `net([[("a0", 100), ("a0", 100)]]) == 100` failed with actual value `200`. That confused me — both items are identical, so why should the answer not be 200?

- **How did you find the cause?**
  I re-read `ISSUES.md` and the problem description: "A repeated ID always has the same payload." This means `("a0", 100)` appearing twice is a **network retry duplicate**, not two separate payments. The `key` (event ID) is the deduplication identifier — same key means same payment, count only once.

- **What change resolved it?**
  Added a `seen = set()`. Before adding an amount, check `if key not in seen`. If new, add amount to total and insert key into `seen`. If already seen, skip it. This gives O(1) lookup per event using Python's hash-set.

- **What would you do differently next time?**
  When a function receives complex data (list of tuples), print one sample input with `print(events[:3])` to see the actual shape before writing logic.

---

## Challenge 3: `state()` boundary conditions — negative refunds and overflow

- **What happened?**
  The original `state()` was: `return "refunded" if refund else "captured"`. It treated any non-zero refund as fully refunded. The tests expected four distinct states: `"captured"`, `"partial"`, `"refunded"`, and `"invalid"`.

- **What did you try first, and what did you observe?**
  I first wrote three conditions (zero → captured, equal → refunded, between → partial) and ran the tests. Most passed but `state(103, 104)` and `state(104, -1)` still failed. I had not considered that refund could be **negative** or **greater than capture** — in my mind "refund" is always a positive number smaller than what was paid.

- **How did you find the cause?**
  I checked `test_contract.py` lines 75-78:
  - `state(103, 104) == "invalid"` → refund exceeds capture (overpayment)
  - `state(104, -1) == "invalid"` → negative refund (data corruption)

  These are **boundary/edge cases** that real payment systems must catch. The `"invalid"` check must come first in the if-elif ladder, before any happy-path logic, because bad data should be rejected immediately.

- **What change resolved it?**
  Restructured the function with guard clause first:
  1. `if refund < 0 or refund > capture` → `"invalid"`
  2. `if refund == 0` → `"captured"`
  3. `if refund == capture` → `"refunded"`
  4. else → `"partial"`

- **What would you do differently next time?**
  For any function that takes numeric input, always ask: "What if it is negative? Zero? Equal? Greater than the other value?" Write these boundary tests even before writing the logic.

---

## Challenge 4: Reference normalisation in `match()` — `tx-3` vs `TX3` vs ` TX-3 `

- **What happened?**
  The `match()` function compared payment references as exact strings. The customer system sends `"tx-3"`, the bank statement says `"TX3"`, and sometimes there are trailing spaces like `" TX-3 "`. All three refer to the same payment but Python treats them as different strings.

- **What did you try first, and what did you observe?**
  I first applied only `.upper()` on both sides. That fixed case sensitivity (`tx-3` → `TX-3`, `TX3` → `TX3`) but `"TX-3" != "TX3"` because of the hyphen. Then I added `.replace('-','')` but `" TX3 " != "TX3"` because of whitespace. Each fix revealed the next layer.

- **How did you find the cause?**
  I noticed `product.py` line 10 already had a `normalized()` helper: `value.strip().replace('-','').upper()`. It applies all three transformations. I also traced `test_extended_contract.py` line 11: `match("tx-100", 100, [[" TX100 ", 100]])` expects `"matched"` — confirming that strip + remove hyphens + uppercase is the full normalisation needed.

- **What change resolved it?**
  Applied `.strip().replace('-','').upper()` to both the input `ref` and each settlement row's reference before comparing. This is the same normalisation that `product.py` uses when processing events.

- **What would you do differently next time?**
  When comparing identifiers from two different data sources (customer app vs bank), always normalise both sides. Check if the codebase already has a normalisation helper before writing a new one.

---

## Challenge 5: `match()` needed to aggregate multiple settlement rows, not find a single exact row

- **What happened?**
  The original logic was `return "matched" if (ref, expected) in map(tuple, rows) else "missing"`. It searched for a single settlement row whose `(reference, amount)` exactly equalled `(ref, expected)`. But in reality a bank can split ₹1000 into two transfers of ₹500 each. The function must **sum all matching rows** and then compare the total.

- **What did you try first, and what did you observe?**
  After fixing normalisation, `match("PAY-1", 101, [("pay1", 40), ("PAY-1", 61)])` still returned `"missing"` even though 40 + 61 = 101. Neither individual row matched the expected amount of 101, so the `in` check failed.

- **How did you find the cause?**
  I traced `test_contract.py` line 129: the expected result is `"matched"` even though no single row has amount 101. The two rows with matching references (`PAY-1` normalised) must be summed: 40 + 61 = 101. The function must also distinguish four outcomes, not just two: `"missing"` (no rows at all), `"matched"` (sum equals expected), `"short"` (sum less), `"excess"` (sum more).

- **What change resolved it?**
  Rewrote the function to:
  1. Normalise the input `ref`.
  2. Filter all rows whose normalised reference matches.
  3. If no rows found → `"missing"`.
  4. Sum the filtered amounts into `settled_total`.
  5. Compare: equal → `"matched"`, less → `"short"`, more → `"excess"`.

- **What would you do differently next time?**
  Read every distinct expected value in the test suite for a function. If there are four possible outputs (`matched`, `missing`, `short`, `excess`) but the current code can only return two (`matched`, `missing`), the entire approach needs rethinking, not just a small tweak.

---

## Challenge 6: Running and understanding the `unittest` test suite

- **What happened?**
  I had never used Python's `unittest` framework before. The command `python3 -m unittest discover -v` printed 300 test results. The baseline was 56 passing and 244 intentional failures. I did not know how to read test names, what `-v` does, or how `assertEqual` reports mismatches.

- **What did you try first, and what did you observe?**
  I ran the command and got a wall of `FAIL` lines with tracebacks. It was overwhelming. I did not know which failures were the ones I need to fix vs which ones are for features I have not touched yet. I also did not understand `test_extended_contract.py`'s `load_tests` pattern — it dynamically generates test cases from a `CASES` list instead of writing individual `test_*` methods.

- **How did you find the cause?**
  I learned that:
  - `test_contract.py` has 60 hand-written tests: 20 for `net`, 20 for `state`, 20 for `match`.
  - `test_extended_contract.py` has 99 parametric tests generated via `load_tests`.
  - `test_scale_contract.py` runs against `data.jsonl` (6000 cases).
  - Fixing all three functions in `workflows.py` should bring all 300 tests to passing.
  - I can run just one test file at a time: `python3 -m unittest test_contract -v`.

- **What change resolved it?**
  I started running tests per file and per function pattern to isolate failures:
  - `python3 -m unittest test_contract.ContractTests.test_net_00 -v` for a single test.
  - After each bug fix, I re-ran the full suite and watched the pass count climb: 56 → ~120 (after `net` fix) → ~200 (after `state` fix) → 300 (after `match` fix).

- **What would you do differently next time?**
  Learn `unittest` basics before starting: how to run a single test, how to read the `FAIL` traceback (it shows `expected` vs `actual`), and what `assertEqual` does. This saves hours of confusion.

---

## Challenge 7: Git workflow — branching, atomic commits, and opening the PR

- **What happened?**
  I had used `git add . && git commit` in college but not much worked with forks, named branches, or pull requests to an upstream repository. `CONTRIBUTING.md` required:
  1. Fork the repo on GitHub
  2. Clone the fork locally
  3. Create branch `evaluation/my-handle`
  4. Make focused commits
  5. Push and open PR to `Zenith-Opensource/ledgermatch:main`

- **What did you try first, and what did you observe?**
  I initially committed everything in one big commit: all three bug fixes, test changes, and documentation together. Then I read the assessment rubric: "focused Git changes" is worth marks under Code Quality (15 marks). One monolithic commit does not show focused changes.

- **How did you find the cause?**
  I re-read `CONTRIBUTING.md` step 8: "Commit focused changes." Each logical change should be a separate commit so the reviewer can see what was fixed and why. Mixing bug fixes with documentation in one commit makes review difficult.

- **What change resolved it?**
  I restructured my commits to be atomic:
  - Commit 1: Fix `net()` duplicate deduplication + add regression test
  - Commit 2: Fix `state()` boundary conditions + add regression test
  - Commit 3: Fix `match()` normalisation and aggregation + add regression test
  - Commit 4: Add original browser feature
  - Commit 5: Complete documentation (`approach.md`, `challenges.md`, `optimizations.md`, `ai-usage.md`)
  Then pushed with `git push -u origin HEAD` and opened the PR with before/after test counts, sample inputs, and screenshots.

- **What would you do differently next time?**
  Commit after each logical unit of work, not at the end. Use `git add -p` (patch mode) to stage only related changes if I accidentally edited multiple things at once.

---

## General reflection

My full journey was: **fork → clone → understand architecture → run failing tests → fix `net()` → fix `state()` → fix `match()` → add regression tests → build browser feature → verify all 300 tests pass → write documentation → atomic commits → open PR**.

The two biggest meta-lessons:
1. **Tests are the specification.** When I was confused about what a function should do, the test cases told me the exact expected input → output mapping. Reading tests first would have saved me hours.
2. **Fix one thing at a time and verify.** Trying to fix all three bugs at once led to confusion about which change affected which test. Fixing one function, running tests, committing, then moving to the next was much cleaner.
