# Approach

## Problem understood

The project had three intentional bugs in the `workflows.py` file.

1. **net():** Duplicate event IDs were counted multiple times. The function needed to count each unique event ID only once.
2. **state():** Refund validation and status conditions were incorrect. The function needed to correctly identify invalid, captured, refunded, and partial refund states.
3. **match():** The function only checked an exact reference and amount pair. It needed to normalize references, combine multiple matching settlement amounts, and return the correct settlement status.
# Approach

## 1. Understanding the Project

The project is called LedgerMatch. Its purpose is to compare payment notifications with settlement records and identify payments that need follow-up.

The project contains three important workflow functions in `workflows.py`:

- `net(events)`
- `state(capture, refund)`
- `match(reference, expected, settlements)`

My task was to understand the existing code, identify the intentional bugs, fix them, and verify that the functions work correctly.

## 2. How I Identified the Problems

I started by exploring the project files and understanding how the application works.

First, I ran the existing test suite using:

`python -m unittest discover -v`

The initial result was:

- Total tests: 300
- Passed: 56
- Failed: 244

This showed that many parts of the project were not behaving as expected.

After that, I inspected `workflows.py` and compared the existing function logic with the expected behaviour described in the assignment.

I focused on three functions:

### Problem 1: net()

**What I found:**

The original function added every event amount directly. It did not check whether an event ID had already been processed.

**Why it was a problem:**

If the same payment event appeared more than once, its amount could be counted multiple times.

**How I fixed it:**

I used a `set()` to store event IDs that had already been processed. Before adding an amount, I checked whether its ID was already present.

### Problem 2: state()

**What I found:**

The original function only checked whether a refund existed. It did not properly validate the refund amount or distinguish between all refund states.

**Why it was a problem:**

It could not correctly identify invalid refunds, partial refunds, and fully refunded payments.

**How I fixed it:**

I added conditions to check:

- Whether the refund is negative or greater than the captured amount.
- Whether the refund is zero.
- Whether the refund equals the captured amount.
- Otherwise, the refund is partial.

### Problem 3: match()

**What I found:**

The original function checked for an exact reference and amount pair in the settlement rows.

**Why it was a problem:**

It did not normalize payment references or combine multiple settlement entries for the same payment.

**How I fixed it:**

I normalized the references by removing spaces and hyphens and converting them to lowercase. Then I collected all settlement amounts belonging to the matching reference and calculated their total.

Finally, I compared the settled amount with the expected amount to return the correct status: `missing`, `matched`, `short`, or `excess`.

## 3. Codebase Exploration

I explored the main Python files to understand how the application is connected.

1. **app.py:** Runs the local HTTP server, handles GET and POST requests, reads user input, and displays results in the browser.

2. **product.py:** Contains the main application logic. It validates datasets, calls workflow functions, and prepares result tables.

3. **inputs.py:** Contains input parsing and validation functions such as `parse()`, `whole()`, and `yesno()`.

4. **workflows.py:** Contains the three core functions responsible for calculating net payments, determining refund states, and matching settlement records.

## 4. Solution Approach

I fixed the three functions separately instead of changing the entire application.

- For `net()`, I used a set to prevent duplicate event IDs from being counted.
- For `state()`, I used conditional statements to handle each refund state.
- For `match()`, I normalized references and combined all matching settlement amounts before comparing totals.

I kept the changes focused on the required workflow logic.

## 5. Data Flow Explanation

The application follows this flow:

1. The user enters payment events, settlement lines, and refund details in the browser.
2. `app.py` receives the input and reads the CSV data.
3. `app.py` passes the datasets to `evaluate()` in `product.py`.
4. `product.py` uses functions from `inputs.py` to parse and validate the input.
5. `product.py` calls the required functions from `workflows.py`.
6. `net()` calculates the expected payment amount.
7. `match()` compares the expected amount with the settlement amount.
8. `state()` determines the refund status.
9. `evaluate()` prepares the result tables and returns them to `app.py`.
10. `app.py` converts the results into HTML and displays them in the browser.

## 6. Testing and Verification

After fixing all three functions, I ran the complete test suite again using:

`python -m unittest discover -v`

The final result was:

- Total tests: 300
- Passed: 300
- Failed: 0

All 300 tests passed successfully after the fixes.
