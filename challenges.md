# Challenges

## Challenge 1
- Had a difficult time understanding the generator expression in `net(events)` in `workflows.py`.
- Asked AI (Gemini) to write it in a standard expanded form for readability.
- Once it was expanded it was straightforward to use `set()` to deduplicate the event IDs.

## Challenge 2
- Initially checked `capture > refund` before checking `refund < 0` in `state(capture, refund)`, which caused negative refunds to return `"partial"` instead of `"invalid"`.
- Reordered the conditions to validate invalid bounds (`refund < 0` or `refund > capture`) first.
- Observed all `state` tests pass.


