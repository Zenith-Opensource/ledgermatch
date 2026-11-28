# Challenges


## Challenge 1: Distinguishing duplicate events from separate settlement rows
- **What happened?** Repeated payment notifications should count once, but separate settlement rows must all count, even when their amounts are identical. Deduplicating by amount would therefore give the wrong result for one of these workflows.
- **What I checked first:** I compared the issue rules and sample rows, paying attention to the event IDs and settlement line IDs rather than just the amounts.
- **How I identified the cause:** Event IDs represent notification identity. Settlement row identities are already unique upstream, so the settlement workflow should include every matching row. A matching row with a zero amount must also be distinguishable from no matching row.
- **What the code does:** `net()` tracks event IDs and counts only their first occurrence. `match()` totals all matching settlement rows and uses a `found` flag to identify the `missing` case.
- **What I would do next time:** Add or run focused regression cases for a repeated event ID, two different IDs with equal amounts, multiple equal-value settlement rows, and a present zero-value settlement row. Record the actual test output after running them.

## Other challenges
Reference formatting and refund boundaries also need careful checks. `match()` normalizes case, hyphens, and outer spaces; `state()` rejects non-positive captures and refunds outside the range from zero through the capture. The supplied contract tests cover these workflow rules. Record any additional obstacle you personally encounter here rather than adding a challenge that did not happen.