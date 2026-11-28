# Approach

## Problem understood
The project is used to check payment notifications, refunds, and settlement amounts. I had to fix three bugs related to duplicate events, refund states, and settlement matching.

## Codebase map
I mainly worked with:
workflows.py - contains the main payment logic.
product.py - processes the input data and creates the results.
inputs.py - checks and converts the input.
app.py - runs the local website.
test_regression.py - contains my regression tests.

The data goes from the website to product.py, which uses the functions in workflows.py and then displays the results.

## Plan
First, I understood the three failing workflows and fixed them one by one. I then ran the supplied tests to make sure the fixes worked.
After that, I added a small Reviewer Summary feature showing the number of payments reviewed, matched payments, follow-ups, and outstanding amount. I also added a regression test for this feature.

## Implementation summary
I changed workflows.py to handle duplicate events, refund states, and settlement matching correctly.
I added the Reviewer Summary in product.py and added tests for the fixed behavior and the new feature in test_regression.py.

## Verification
I ran:
python3 -m unittest -v test_regression
Result: 5 tests passed.

I also ran:
python3 -m unittest discover -v
Result: 305 tests passed.

