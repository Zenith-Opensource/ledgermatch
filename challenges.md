# Challenges

## Challenge 1: Duplicate payment events

- What happened?

  Duplicate payment event IDs were being counted more than once, which could produce an incorrect net payment total.

- What did you try first, and what did you observe?

  I inspected the existing workflow and compared its output with the expected behavior in the contract tests.

- How did you find the cause?

  The workflow needed to remember which event IDs had already been processed.

- What change resolved it?

  I used a Python set to track previously seen event IDs and included an amount only for the first occurrence.

- What would you do differently next time?

  I would identify duplicate-handling requirements and boundary cases before modifying the implementation.

## Challenge 2: Refund boundary conditions

- What happened?

  Refund states needed to distinguish zero refunds, partial refunds, full refunds, negative refunds and refunds exceeding the capture.

- What did you try first, and what did you observe?

  I checked the expected classifications against the supplied tests.

- How did you find the cause?

  The conditions needed to cover the exact equality boundaries as well as invalid values.

- What change resolved it?

  I organized the conditions in `state()` to check invalid amounts, zero refunds, full refunds and partial refunds.

- What would you do differently next time?

  I would write boundary tests for equality and invalid amounts earlier.

## Challenge 3: Settlement reference matching

- What happened?

  References could represent the same payment while differing in capitalization, hyphens or surrounding whitespace.

- What did you try first, and what did you observe?

  I examined the matching test cases and the settlement row structure.

- How did you find the cause?

  Direct string comparison did not account for the permitted reference formatting differences.

- What change resolved it?

  I normalized both references by stripping whitespace, removing hyphens and using case-insensitive comparison. I also summed all matching settlement rows.

- What would you do differently next time?

  I would define a normalization rule before implementing matching.

## Challenge 4: Associating follow-up notes with payments

- What happened?

  A finance reviewer needed a way to record an explanation or next action for a payment that required further investigation.

- What did you try first, and what did you observe?

  I inspected how `product.py` generated reconciliation result rows and how payment references were handled.

- How did you approach the problem?

  Notes needed to be associated with the correct payment reference, even when references contained differences in capitalization or hyphen formatting.

- What change resolved it?

  I added a `notes_by_ref` dictionary in `product.py`. Normalized payment references are used as dictionary keys, allowing the corresponding note to be retrieved when building the payment result rows.

- What would you do differently next time?

  I would define the relationship between notes and payment references before implementing the feature and identify invalid-reference cases earlier.

## Challenge 5: Making the notes field optional

- What happened?

  Follow-up notes should not be compulsory because not every payment needs an additional explanation.

- What did you try first, and what did you observe?

  The existing browser form and input validation expected complete input rows for every field.

- How did you find the cause?

  The notes field was being handled like the mandatory payment, settlement and refund inputs.

- What change resolved it?

  I changed `app.py` so the notes textarea is not marked as required. I also added backend handling for an empty notes field, allowing the rest of the reconciliation process to continue.

- What would you do differently next time?

  I would identify optional and mandatory inputs separately when designing the form and its validation logic.

## Challenge 6: Validating follow-up notes

- What happened?

  Notes referring to nonexistent payments or multiple notes for the same payment could create confusing or incorrect review information.

- What did you try first, and what did you observe?

  I tested notes against the payment references available in the input data.

- How did you find the cause?

  The feature needed to validate references and prevent duplicate note entries before associating them with payments.

- What change resolved it?

  I added validation in `product.py` to reject unknown payment references and duplicate notes for the same normalized payment reference.

- What would you do differently next time?

  I would identify invalid input scenarios alongside the normal feature requirements and convert them into regression tests earlier.

## Other challenges

I also needed to understand how the browser application connected to the Python workflows. I inspected `app.py`, `product.py`, `inputs.py`, `index.html` and `style.css` to trace the input and result flow.

I verified the original workflows independently through Python commands and the browser application. I also tested the Payment Follow-up Notes feature with normal and invalid inputs.

Additional regression tests were added to help ensure that the original workflow fixes and new feature continue to work after future code changes.