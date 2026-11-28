# Approach

## Problem understood

There were three bugs in the project. Duplicate payments were getting counted twice, refund status was incorrect and settlement amounts were not getting matched properly.

## Codebase map

- app.py - Runs the website.
- index.html - Contains the structure of the website.
- style.css - Handles the design.
- product.py - Processes the payment data.
- inputs.py - Handles input validation.
- workflows.py - Contains the main logic of the project.
- test_contract.py - Checks whether the functions work correctly.

The user enters data on the website, which is passed to the Python backend. The backend performs the calculations and displays the results on the website.

## Plan

First, I ran all the test cases to check how many were failing. Then I decided to solve the three bugs one by one and run the tests after making changes.

## Implementation summary

I made the following changes in [workflows.py](workflows.py):

- In net(), I used a set to store event IDs so that the same ID does not get counted twice.
- In state(), I used if-elif-else conditions to check different refund amounts.
- In match(), I removed hyphens and spaces from the ends of references and converted them to lowercase. Then I added the matching settlement amounts and compared the total with the expected amount.

## Verification

I used the following commands:

- `python -m unittest discover -v`
- `python app.py`

Initially, 244 out of 300 test cases were failing.

After fixing the first two bugs, the number of failed tests reduced to 84.

I fixed the third bug and checked the website again. Payment A was matched correctly and payment B showed a shortage of 100 paise. The refund status was also correct.

Initially, the website was showing old results, but after restarting the server, it showed the correct output.