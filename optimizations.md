# Optimizations

## Implemented
<!-- Describe any improvement to speed, memory use, reliability, clarity, or usability. Include a before-and-after measurement if you have one; do not invent measurements. -->

Used a set in net() to prevent duplicate events from being counted.
Added reference normalization for more reliable settlement matching.
Used a running total to calculate settlement amounts.
Moved normalized() to workflows.py to resolve circular imports.
Added CSV report generation and download functionality.
Reused get_tables() to avoid duplicating input validation and report-generation logic.

## Considered but not implemented
<!-- Describe other options and why you did not implement them within the evaluation scope. -->

Further code optimization was not done because the focus was on fixing the required functionality.
No performance measurements were conducted.

## Future improvements
<!-- List the next improvements you would make with more time, data, or production infrastructure. -->

Add more regression tests for edge cases.
Improve error handling for invalid inputs.
Test performance with larger datasets.
Explore ways to improve report generation for larger records.