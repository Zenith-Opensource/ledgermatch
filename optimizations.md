# Optimizations
# Optimizations

## 1. Implemented

I made the following improvements while fixing the three workflow functions.

### Duplicate Event Handling
- Used a `set()` in `net()` to track already processed event IDs.
- Duplicate events are ignored instead of being counted multiple times.
- This improves reliability and avoids unnecessary repeated processing.

### Refund Validation
- Added clear conditional checks in `state()`.
- Separated invalid, captured, refunded, and partial refund cases.
- This makes the function easier to understand and maintain.

### Settlement Matching
- Normalized payment references in `match()` by removing spaces and hyphens and converting them to lowercase.
- Collected all matching settlement amounts before comparing totals.
- This supports multiple settlement entries for the same payment.

### Testing Results
- Before fixes: 56 out of 300 tests passed.
- After fixes: 300 out of 300 tests passed.

The test results show improved correctness and reliability. No specific speed or memory benchmark was performed.

## 2. Considered but Not Implemented

### Changing the Application Structure
I considered whether the application structure needed changes. However, the required problems were limited to three workflow functions, so I avoided modifying unrelated files.

### Adding More Complex Data Structures
More complex data structures could be used for larger datasets, but they were not necessary for the current evaluation requirements.

### Performance Benchmarking
I did not perform detailed speed or memory benchmarks because the evaluation focused on correctness and passing the existing test suite.

## 3. Future Improvements

With more time and larger datasets, I would consider:

1. Adding performance benchmarks for large payment and settlement datasets.
2. Adding more edge-case tests for duplicate events and unusual payment references.
3. Improving error messages to make invalid input easier to understand.
4. Testing the application with larger datasets to identify possible performance bottlenecks.
5. Adding integration tests to verify the complete flow from browser input to final results.