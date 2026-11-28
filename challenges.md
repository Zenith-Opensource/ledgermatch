 # Challenges

## Challenge 1
- What happened? The test files were in the repository root, not inside a `tests` folder.
- What did you try first, and what did you observe? I first tried commands that expected a `tests` folder. They failed because that folder did not exist.
- How did you find the cause? I listed the repository root and found `test_contract.py`, `test_extended_contract.py`, and `test_scale_contract.py` there.
- What change resolved it? I ran unittest with the test module names directly from the repository root.
- What would you do differently next time? I would inspect the project folders before choosing a test command.

## Other challenges

### Settlement reference normalization
- What happened? A browser check showed that `A` and `A-01` were treated as different payments after hyphens were removed.
- What did you try first, and what did you observe? I compared normalized references, but the example produced separate `A` and `A01` rows.
- How did you find the cause? I traced how `product.py` grouped references and prepared settlement rows before calling the workflow.
- What change resolved it? I updated the product calculation to group payment and settlement references using the same normalized value.
- What would you do differently next time? I would test a differently formatted reference in the browser before considering the workflow complete.

### Browser editing
- What happened? The browser retained edited input values during the reconciliation check.
- What did you try first, and what did you observe? I changed input rows and saw unexpected missing and excess results.
- How did you find the cause? I checked the values displayed in the form and noticed the reference text had changed.
- What change resolved it? I restored the example inputs and checked the normal and edge cases separately.
- What would you do differently next time? I would write down the exact input rows before each browser check.