# Approach

## Problem understood
The main purpose of LedgerMatch is to help a shop check whether its payments and refunds are correct or not.

I found three problems in the existing code: (they were given in the pdf lol)

1. The same payment notification was being counted more than once.
2. Refunds were not being checked properly.
3. Settlement amounts were not being added and compared correctly.

My goal was to fix these problems so that we get the correct results.


## Codebase map
I mainly worked with workflows.py.

This file contains three functions:

net() – Calculates the total payment amount.
state() – Checks the refund status.
match() – Checks whether the settlement amount is correct.

I also used "python3 -m unittest discover -v" after changes to see whether errors were reduced or not.



## Plan
The planning was very simple. I decided to fix one problem at a time.

1. Duplicate payment problem

I used a set to remember payment IDs that were already counted. If an ID appeared again, I skipped it.

2. Refund problem

I added conditions to check whether the refund was zero, partial, complete, negative or greater than the original payment.

3. Settlement problem

I cleaned the payment references by removing extra spaces, hyphens and capital-letter differences. Then I added all matching settlement amounts and compared the total with the expected amount.

## Implementation summary
All three changes were made in workflows.py.

net() now counts each event ID only once.
state() now returns captured, partial, refunded or invalid.
match() now returns missing, matched, short or excess.

## Verification

I used the supplied tests to check the changes.

I also tried small examples to understand whether the functions were returning the expected results.

Full test command:

python3 -m unittest discover -v

Final test result: [Ran 300 tests in 0.035s

OK]


