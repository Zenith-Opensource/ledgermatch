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