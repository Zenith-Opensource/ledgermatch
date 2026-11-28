# Challenges

## Challenge 1: Duplicate payment events
- **What happened?** The `net()` function counted duplicate payment events more than once.
- **What did I try first?** I initially summed all event amounts without checking event IDs.
- **How did I find the cause?** I tested the function with repeated event IDs and noticed that duplicate amounts were included.
- **What change resolved it?** I used a set to track processed event IDs and skipped events that were already seen.
- **What would I do differently next time?** I would check duplicate cases before writing the main logic.

## Challenge 2: Circular imports
- **What happened?** Python raised an ImportError while importing functions from `workflows.py`.
- **How did I find the cause?** I noticed that `workflows.py` imported from `product.py`, while `product.py` also imported from `workflows.py`.
- **What change resolved it?** I removed the unnecessary cross-import and defined the normalization function in `workflows.py`.
- **What would I do differently next time?** I would plan module dependencies more carefully.

## Challenge 3: Settlement reconciliation
- **What happened?** The `match()` function returned `missing` even when multiple settlement rows added up to the expected amount.
- **How did I find the cause?** I inspected failing test cases and realized that the function was comparing a single row instead of summing all matching rows.
- **What change resolved it?** I updated the logic to normalize references and calculate the total of matching settlement rows.
- **What would I do differently next time?** I would test multiple matching rows and different reference formats earlier.

## Challenge 4: Regression testing
- **What happened?** Fixing the original issues needed additional verification to ensure that the same bugs did not return.
- **How did I approach it?** I created a separate `test_regression.py` file instead of modifying the existing test files.
- **What change resolved it?** I added tests for duplicate events, invalid refunds, settlement matching, missing settlements, reversals, full refunds, short settlements and excess settlements.
- **What would I do differently next time?** I would write regression tests immediately after fixing each bug.

## Challenge 5: Dashboard feature implementation
- **What happened?** While adding the Ledger Summary and Pending Settlement table, I encountered a `NameError` because `outstanding_rows` had not been defined.
- **How did I find the cause?** I checked the variable references and realized that the table loop was using a variable that had not been created.
- **What change resolved it?** I created `outstanding_rows` by filtering transactions with a positive settlement difference.
- **What would I do differently next time?** I would define and verify the data used by each dashboard section before generating its HTML.