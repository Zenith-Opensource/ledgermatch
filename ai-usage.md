# AI Tool Use

AI coding assistant (Antigravity IDE assistant) was used as a learning and guidance partner during this task.

## What I asked for
1. **Codebase walkthrough & data flow:** Asked for an explanation of how `app.py`, `product.py`, `inputs.py`, `workflows.py`, `demo.py`, and the test suites connect together, in simple terms.
2. **Planning & documentation structuring:** Asked for help organizing `approach.md`, `challenges.md`, and `optimizations.md` based on my understanding and beginner-level Python background.
3. **Bug-fix guidance:** Discussed the logic for deduplicating events with a `set` in `net()`, handling boundary conditions in `state()`, and normalizing references + summing split rows in `match()`.
4. **Original browser feature & debugging:** Asked for a beginner-friendly HTML/CSS + Python feature idea (Summary table and status badges) and help diagnosing why port 8765 was serving an older process.

## What I accepted or changed
- Kept the solutions simple and readable using core Python constructs (`set`, `if-elif-else`, `.strip().replace("-", "").upper()`, `sum()`) so I can explain every line in my viva.
- Followed an incremental commit workflow on branch `evaluation/moksh` rather than committing everything at once.
- Hand-wrote and fixed indentation issues in `test_regression.py` while learning `unittest.TestCase`.

## How I verified the result
- Ran `python3 -m unittest discover -v` after each fix and observed the test count progress from baseline `56 passing / 244 failures` to `305 tests in 0.002s — OK`.
- Ran `python3 demo.py` to verify all 6,000 cases (`{'net': 2000, 'state': 2000, 'match': 2000}`).
- Verified the browser UI locally (`app.py`) and checked HTML rendering for both the Summary table and colored status badges.
