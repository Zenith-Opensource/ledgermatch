# Challenges

## Challenge 1: Understanding the project structure

- What happened?
  Initially, I found `workflows.py` very small and was unsure where the main application logic was located.

- What did I try first, and what did I observe?
  I inspected the other Python and HTML files to understand their responsibilities.

- How did I find the cause?
  I understood that `workflows.py` contains the core payment calculation functions, while `app.py`, `inputs.py`, and `product.py` handle the application flow and input processing.

- What change resolved it?
  I mapped the flow of data from the browser through the Python modules to the final results.

- What would I do differently next time?
  I would inspect the project structure and understand how modules interact before modifying code.

## Challenge 2: Preventing duplicate events

- What happened?
  Duplicate event IDs could cause payment amounts to be counted more than once.

- What did I try?
  I used a Python set to remember event IDs that had already been processed.

- How did I resolve it?
  Before adding an amount, I checked whether its event ID was already present in the set.

## Challenge 3: Matching payment references

- What happened?
  The same payment reference could have different capitalization, whitespace, or hyphen formatting.

- How did I resolve it?
  I normalized references using `strip()`, `upper()`, and `replace()` before comparing them.

## Verification challenges

I ran the supplied unit tests after implementing the fixes. All supplied test cases passed.

I still need to complete my own regression tests and original browser feature as part of the evaluation.