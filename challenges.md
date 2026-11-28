# Challenges

<!-- This file is compulsory. Write a truthful account of the work, including places where you got stuck. A challenge can be a confusing data shape, a bug that was hard to reproduce, an unfamiliar library, or an approach that did not work. -->

## Challenge 1: Duplicate Events

What happened? Duplicate events were being counted more than once.
What I tried first: I tried using a set to store event IDs.
How I found the cause: I realised I was not checking whether an event ID already existed before adding its amount.
What resolved it: Used a set and a running total to avoid duplicate counting.
What I learned: I should understand the data structure before writing the logic.

## Challenge 2: Refund Status

What happened? Refunds were not being classified correctly.
What I tried first: I used a simple condition to check whether a refund existed.
How I found the cause: I realised that partial and full refunds needed different conditions.
What resolved it: Added separate conditions for captured, partial, refunded, and invalid payments.
What I learned: I should consider edge cases before writing conditions.

## Challenge 3: Settlement Matching

What happened? Multiple settlement records were not being added correctly.
What I tried first: I checked whether a reference and amount existed together in the records.
How I found the cause: I realised that multiple rows could belong to the same payment.
What resolved it: Used a running total and a Boolean variable to track matching records.
What I learned: I should check all matching records before deciding the final status.

## Other challenges
<!-- Add a section for each significant obstacle. If you had no major blockers, explain what you checked to confirm the work was straightforward. -->

What happened? I faced an ImportError due to circular imports between products.py and workflows.py.
What I tried first: Both files were importing functions from each other.
How I found the cause: I realised that each module depended on the other.
What resolved it: Removed normalized() from products.py and moved it to workflows.py.
What I learned: I should avoid circular imports by keeping shared functions in an appropriate module.