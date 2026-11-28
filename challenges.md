# Challenges

## Challenge 1: Duplicate payment events

- What happened?
  Duplicate payment event IDs were being counted more than once,
  which could produce an incorrect net payment total.

- What did you try first, and what did you observe?
  I inspected the existing workflow and compared its output with the
  expected behavior in the contract tests.

- How did you find the cause?
  The workflow needed to remember which event IDs had already been processed.

- What change resolved it?
  I used a Python set to track previously seen event IDs and included
  an amount only for the first occurrence.

- What would you do differently next time?
  I would identify duplicate-handling requirements and boundary cases
  before modifying the implementation.

## Challenge 2: Refund boundary conditions

- What happened?
  Refund states needed to distinguish zero refunds, partial refunds,
  full refunds, negative refunds and refunds exceeding the capture.

- What did you try first, and what did you observe?
  I checked the expected classifications against the supplied tests.

- How did you find the cause?
  The conditions needed to cover the exact equality boundaries as well
  as invalid values.

- What change resolved it?
  I organized the conditions in `state()` to check invalid amounts,
  zero refunds, full refunds and partial refunds.

- What would you do differently next time?
  I would write boundary tests for equality and invalid amounts earlier.

## Challenge 3: Settlement reference matching

- What happened?
  References could represent the same payment while differing in
  capitalization, hyphens or surrounding whitespace.

- What did you try first, and what did you observe?
  I examined the matching test cases and the settlement row structure.

- How did you find the cause?
  Direct string comparison did not account for the permitted reference
  formatting differences.

- What change resolved it?
  I normalized both references by stripping whitespace, removing
  hyphens and using case-insensitive comparison. I also summed all
  matching settlement rows.

- What would you do differently next time?
  I would define a normalization rule before implementing matching.

## Other challenges

I also needed to understand how the browser application connected to
the Python workflows. I inspected `app.py`, `product.py`, `inputs.py`,
`index.html` and `style.css` to trace the input and result flow.

I verified the workflows independently through Python commands and
the browser application. I also ran the supplied and additional tests
to check that the fixes worked together.
