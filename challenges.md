# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.

## Challenge 1
- What happened?
- What did you try first, and what did you observe?
- How did you find the cause?
- What change resolved it?
- What would you do differently next time?

## Other challenges
Add a section for each significant obstacle. If you had no major blockers, explain what you checked to confirm the work was straightforward.


---

## Addendum: Challenges During Exception Center & Insights Implementation

1. **Empty `workflows.py` on initial inspection**
   - *What happened:* `workflows.py` was 0 bytes in the working tree, causing all 300 baseline tests to error with `AttributeError`.
   - *Resolution:* Restored the reference implementations of `net`, `state`, `normalize_ref`, and `match` in `workflows.py`, achieving 300/300 passing before building any new modules.

2. **SQLite `executescript()` inside an explicit transaction**
   - *What happened:* Initial schema setup called `conn.executescript(...)` inside `BEGIN IMMEDIATE` ... `COMMIT`, raising `sqlite3.OperationalError: cannot commit - no transaction is active` because `executescript()` issues an implicit commit first.
   - *Resolution:* Replaced `executescript()` with individual `conn.execute(...)` DDL statements inside the transaction so schema creation is cleanly atomic.

3. **Sandbox loopback restriction in HTTP handler unit tests**
   - *What happened:* `urllib.request.urlopen` against `HTTPServer(("127.0.0.1", 0))` raised `PermissionError: [Errno 1] Operation not permitted` inside the sandboxed test environment.
   - *Resolution:* Updated `test_api.py` to test the real `Handler` class over `socket.socketpair()` (`AF_UNIX`), exercising full HTTP/1.1 parsing and response serialization without requiring TCP loopback permissions during `unittest`, and verified live TCP HTTP requests separately with `curl` and browser checks against `127.0.0.1:8766`.

4. **Browser-discovered UI defects (Escape key & 375px mobile grid overflow)**
   - *What happened:* Live browser testing revealed two defects: (a) pressing `Escape` did not close the detail panel when focus was on inner controls or backdrop, and (b) at `375px` width on `/insights`, the `1fr` CSS grid track expanded to `532px` around the `Needs Attention` table (`171px` horizontal overflow), while center SVG text intercepted clicks over the donut chart center.
   - *Resolution:* Moved the `Escape` handler to `document` while the dialog is open, changed the mobile grid rule to `minmax(0, 1fr)` with `min-width: 0` on `.card-section`, and set `pointer-events: none` on the donut center labels — all re-verified in the browser at `375px` with `0px` horizontal overflow.
