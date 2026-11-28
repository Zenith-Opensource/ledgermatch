# Challenges I Encountered

**Name: Naman Chaudhary**

## 1. Getting a baseline

Before changing the code, I ran the test suite. I saw 300 tests run, with 56 passing and 244 failing. This helped me confirm that the starter had problems to work through instead of treating the failures as something caused by my changes.

## 2. Duplicate payment events

The payment workflow needed to avoid counting the same event more than once. The fix uses event IDs to keep track of which events have already been included. I need to understand why this tracking is appropriate and how the tests cover repeated IDs.

## 3. Refund classification

Refunds need to be classified based on their amount relative to the capture. The logic uses explicit boundary checks so that zero, partial, full, negative and excessive refunds are not treated as the same case.

## 4. Settlement references

One failure I saw in the test output was:

```python
match('pay-49', 1833, [(' PAY49 ', 1783), ('Pay-49', 50)])
```

The starter returned `missing`, although the two settlement rows add up to 1,833 and their references should be considered equivalent after normalization. The corrected logic normalizes the reference and sums the matching rows.

## 5. What I learned / still need to review

The test run is useful evidence, but passing tests alone does not mean I can explain every implementation detail. I am reviewing the functions, test cases and notes feature so I can explain the decisions and limitations during a review or viva.

## AI assistance

I used ChatGPT to inspect the project, suggest and implement code changes, add regression tests, and help draft these notes. I am keeping this disclosure and will review the code so I can explain the work.
