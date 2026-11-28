# Challenges

## Challenge 1: Hidden slide-over drawer occluding page pointer events
- **What happened?** During live browser verification of `http://127.0.0.1:8766`, the closed Exception Detail slide-over drawer (`<aside id="exception-drawer" class="drawer" hidden>`) remained visually rendered over the right side of the viewport and intercepted mouse clicks (`ELEMENT_OCCLUDED`) on header tabs, KPI cards, and table action buttons.
- **What did you try first, and what did you observe?** Inspected the computed styles and markup of `#exception-drawer`: the `hidden` HTML attribute was properly present on initial load and after closing, yet the panel stayed visible.
- **How did you find the cause?** `.drawer` in `style.css` declared `display: flex;`, which overrides the browser user-agent stylesheet rule `[hidden] { display: none; }` due to CSS cascade specificity/author precedence.
- **What change resolved it?** Added an explicit global `[hidden] { display: none !important; }` rule in `style.css` so any hidden panel, backdrop, alert, or drawer is reliably removed from layout and hit-testing.
- **What would you do differently next time?** Always pair custom `display` declarations (`flex`/`grid`) on toggleable overlays with an explicit `[hidden] { display: none !important; }` rule from the start.

## Challenge 2: Mobile horizontal overflow on Exception Center tables
- **What happened?** At a `390x844` mobile viewport, the Insights Dashboard fit cleanly within `390px`, but switching to the Exception Investigation Center caused `html`, `body`, and `header` to expand to `817px` wide.
- **What did you try first, and what did you observe?** Checked `.table-scroll { overflow-x: auto; }` and confirmed the inner `<table>` (`~1197px` wide) was pushing its parent grid/card containers wider instead of scrolling inside `.table-scroll`.
- **How did you find the cause?** CSS Grid and Flex items default to `min-width: auto`, allowing wide descendants like tables to expand `.card`, `.view-panel`, and `.main-content` beyond the viewport width.
- **What change resolved it?** Added `min-width: 0; max-width: 100%;` across `.view-panel`, `.card`, `.workbench-results`, and grid/flex children, plus `overflow-x: clip` on `html`, `body`, and `.app-shell` in `style.css`.
- **What would you do differently next time?** Test every tab/table view at `390px` viewport width during initial CSS layout implementation, not only the landing tab.

## Challenge 3: Sandbox socket restrictions in automated tests
- **What happened?** Running `unittest` with a live loopback `HTTPServer` inside the sandboxed test environment raised `PermissionError: [Errno 1] Operation not permitted` on `socket.connect()`.
- **How did you find the cause?** The execution sandbox restricts loopback client sockets during `unittest`, even though `LedgerMatchHandler` itself is pure Python HTTP request/response logic.
- **What change resolved it?** Kept `create_server()` for real server launches (`app.py`) and updated `HttpHandlerIntegrationTests` in `test_features.py` to invoke `LedgerMatchHandler.do_GET` and `do_POST` directly with in-memory `BytesIO` streams against a real temporary SQLite `InvestigationStore`, allowing all 312 tests to execute reliably in ~0.02s in any environment.

## Challenge 4: Empty settlement batch edge case
- **What happened?** The original `app.py` required 1–200 non-empty rows for all three CSV fields (`events`, `settled`, `refunds`), which prevented testing an operational scenario where payments exist (`events`) but zero settlement lines have arrived yet (all payments `Missing`).
- **What change resolved it?** Updated `parse_csv_inputs` in `reconciliation.py` to require at least 1 row for `events` while allowing empty `settled` or `refunds` inputs (0 rows), while still validating that any non-empty rows are complete and well-formed.
