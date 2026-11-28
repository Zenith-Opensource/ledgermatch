# Challenges

## Challenge 1 — Duplicate event notifications
- Observed: repeated event IDs inflated totals.
- Resolution: tracked IDs in a set and only accumulated the first occurrence.
- Verification: contract, extended, scale and regression tests passed.

## Challenge 2 — Refund boundaries
- Observed: the starter classified any truthy refund as refunded and did not validate the refund range.
- Resolution: explicit range and equality checks distinguish captured, partial, refunded and invalid.
- Verification: boundary regression tests and the supplied suites passed.

## Challenge 3 — Reference matching and settlement aggregation
- Observed: the starter compared the entire `(reference, expected)` tuple to rows, which did not normalize references or aggregate amounts. The screenshot failure (`pay-49`, 1,833 expected, rows of 1,783 and 50) was observed as `missing` rather than `matched`.
- Resolution: normalized references and summed all corresponding settlement row amounts before classification.
- Verification: regression case for the screenshot scenario and the supplied suites passed.

## Original feature
Optional investigation notes can be entered by payment reference and appear in a separate report. They do not alter calculated balances. The browser form's notes field is optional.

## AI-assisted work
AI assistance was used to inspect and modify code and documentation. I should review and understand the changes before submitting and during the viva.
