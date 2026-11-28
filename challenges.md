# Challenges

This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work.


## Challenge 1: Understanding the duplicate event calculation

- **What happened?** The `net()` function counted duplicate payment notifications, causing the calculated payment total to be higher than expected.
- **What did I try first, and what did I observe?** I examined the failing test, `test_net_01`, where the expected output was `1000` but the actual output was `2000`.
- **How did I find the cause?** I traced the calculation in `workflows.py` and found that it was adding every event amount without checking whether an event ID had already been processed.
- **What change resolved it?** I used a set to track processed event IDs and included each event only once.
- **What would I do differently next time?** I would inspect duplicate records and expected outputs early, before changing the calculation logic.

## Challenge 2: Correcting refund state conditions

- **What happened?** The refund state calculation needed to distinguish between zero, partial, full, and invalid refunds.
- **What did I try first, and what did I observe?** I examined the existing conditions and compared them with the expected behavior in the problem statement.
- **How did I find the cause?** I identified that the conditions needed to handle boundary cases explicitly, especially refunds greater than the captured amount and refunds equal to the captured amount.
- **What change resolved it?** I updated `state()` to check invalid values first, followed by zero, full, and partial refunds.
- **What would I do differently next time?** I would write down the boundary cases before implementing conditional logic.

## Challenge 3: Settlement reference matching

- **What happened?** Settlement references could have different formatting, such as differences in letter case, hyphens, or surrounding spaces.
- **What did I try first, and what did I observe?** I examined the matching logic and the example records in the problem statement.
- **How did I find the cause?** I found that references needed to be normalized before comparing them. I also needed to calculate the total from matching settlement rows.
- **What change resolved it?** I updated `match()` to normalize references and distinguish between missing, matched, short, and excess settlements.
- **What would I do differently next time?** I would test differently formatted references and settlement boundary cases separately.

## Challenge 4: Understanding the feature test input structure

- **What happened?** My first version of the work queue feature test used an input structure that did not match what `product.evaluate()` expected.
- **What did I try first, and what did I observe?** I initially supplied the records as raw strings. The test did not work with the expected input format.
- **How did I find the cause?** I compared the test input with the parsing logic in `product.py` and identified that the records needed to be supplied as lists of rows.
- **What change resolved it?** I changed the test data to use lists of rows with the expected fields.
- **What would I do differently next time?** I would inspect the input parsing function before writing tests for a new feature.

## Challenge 5: Designing the Payment Exception Work Queue

- **What happened?** I needed to decide how to prioritize different payment exceptions so that the feature would be useful to a finance reviewer.
- **What did I try first, and what did I observe?** I considered showing the reconciliation results without prioritization, but that would leave reviewers to decide which issue to investigate first.
- **How did I find the cause?** I considered the severity of each exception and the need to distinguish urgent issues from normal payments.
- **What change resolved it?** I implemented four priority levels: Critical, High, Review, and Normal. The queue also displays reasons and open or cleared status.
- **What would I do differently next time?** I would define the priority rules and test scenarios before implementing the feature.

## Final reflection

The most useful lesson from this task was that debugging is not just about changing code until tests pass. Understanding the expected behavior, examining the actual input structure, identifying boundary cases, and writing regression tests are equally important.