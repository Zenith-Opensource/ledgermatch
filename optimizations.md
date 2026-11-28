# Optimizations

## Implemented

### 1. Duplicate event handling
The `net()` function uses a set to track event IDs that have already been processed. This prevents duplicate payment notifications from being counted more than once.

### 2. Settlement matching reliability
The `match()` function normalizes payment references by removing hyphens, trimming surrounding whitespace, and ignoring case. It also sums all matching settlement rows.

A separate `found` flag distinguishes a missing settlement from an existing settlement with a zero amount.

### 3. Refund validation
The `state()` function checks invalid capture and refund values before classifying the refund state. This improves the reliability of refund results.

### 4. Verification
The complete test suite passed all 300 tests. The demo and browser scenario also produced the expected results.

No before-and-after performance measurements were collected.

## Considered but not implemented

No additional performance optimization was implemented during this evaluation. The work focused on correcting the required workflow behavior and verifying the application.

I kept the existing application structure rather than introducing additional dependencies or changing unrelated files.

Future improvements

Add more regression tests for unusual payment and settlement inputs.

Improve input validation and error messages.

Add performance benchmarks for larger datasets.

Consider persistent storage if the application needs to support real campus shop records.

Improve automated testing of the browser interface.