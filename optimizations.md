# Optimizations

## Implemented
<!-- Describe any improvement to speed, memory use, reliability, clarity, or usability. Include a before-and-after measurement if you have one; do not invent measurements. -->

Used a set in net() to avoid counting duplicate events.
Used reference normalization to improve settlement matching.
Used a running total to calculate settlement amounts.
Moved normalized() to workflows.py to resolve circular imports.

## Considered but not implemented
<!-- Describe other options and why you did not implement them within the evaluation scope. -->

Further code optimization was not done because the focus was on fixing the required functionality.
No performance measurements were conducted.

## Future improvements
<!-- List the next improvements you would make with more time, data, or production infrastructure. -->

Run all assignment unit tests.
Add more test cases for edge conditions.
Improve error handling for invalid input.
Test performance with larger datasets.