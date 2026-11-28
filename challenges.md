# Challenges

## Challenge 1: Distinguishing a present zero-paise settlement from a missing settlement
- **What happened?** When expected net payment is `0` paise, a payment with no settlement rows at all must return `missing`, whereas a payment with an explicit `0`-paise settlement row (`[("TX3", 0)]`) must return `matched`.
- **What did you try first, and what did you observe?** Checking `if sum(matching_amounts) == 0` treated both cases identically and misclassified missing rows as matched when `expected == 0`.
- **How did you find the cause?** Reviewing the boundary examples showed that presence of a settlement record (`len(matching_amounts) > 0`) must be evaluated before summing amounts.
- **What change resolved it?** Checked `if not matching_amounts: return "missing"` first in `match()`, before computing `settled = sum(matching_amounts)`.
- **What would you do differently next time?** Write boundary unit tests for zero-value inputs before implementing comparison logic.

## Challenge 2: Preventing silent loss of unlinked ("ghost") settlement lines
- **What happened?** In the starter `product.py`, balances were built strictly by iterating over normalized references found in `events`. Any settlement line whose reference had a typo or lacked a corresponding event notification vanished completely from the output.
- **What did you try first, and what did you observe?** Initially focused only on sorting known exceptions, which still left unlinked bank transfers invisible to the reviewer.
- **How did you find the cause?** Compared the set of normalized references in `settled` against `known_event_refs` from `events`.
- **What change resolved it?** Added an `orphan_lines` filter in `product.evaluate()` to surface all unlinked settlement rows in a dedicated table and cross-match them against `short` or `missing` exceptions when an orphan amount equals the exact paise shortfall.
- **What would you do differently next time?** Reconcile both sides of a two-sided ledger (events-to-settlements and settlements-to-events) from the start.

## Challenge 3: Allowing optional reviewer follow-up notes in the web form without breaking strict CSV validation
- **What happened?** `app.py` enforced `required` and non-empty row checks on every field in `FIELDS`. Making the new `notes` field required prevented reviewers from running reconciliation without typing a note.
- **What did you try first, and what did you observe?** Submitting an empty `notes` box raised `ValueError: Reviewer follow-up notes: enter 1 to 200 complete rows`.
- **How did you find the cause?** Traced `render()` in `app.py` where `csv.reader` ran unconditionally on all fields.
- **What change resolved it?** Exempted `key == 'notes'` from the HTML `required` attribute and allowed empty text to evaluate to `[]`, while still validating malformed non-empty note rows.
- **What would you do differently next time?** Define optional vs. required field metadata directly in `product.py`.
