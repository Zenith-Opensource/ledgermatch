# Optimizations
## Implemented

The following improvements were made during the evaluation:

1. **Payment Reference Normalization:** Standardized payment references by removing hyphens and unnecessary whitespace and converting them to lowercase. This helps match records even when references have different formatting.

2. **Dictionary-Based Refund Lookup:** Used a dictionary to associate refund states with normalized payment references, allowing efficient lookups without repeatedly searching through refund records.

3. **Settlement Aggregation:** Ensured that distinct settlement rows for the same normalized payment reference are considered together when calculating the settled amount.

4. **Priority-Based Exception Organization:** Organized the Payment Exception Work Queue using Critical, High, Review and Normal priority levels so that urgent issues are easier to identify.

5. **Modular Code Structure:** Kept input processing, reconciliation calculations and reporting logic separated, making the code easier to understand, debug and maintain.

No formal before-and-after performance benchmarks were conducted, so no numerical performance improvements are claimed.

## Considered but Not Implemented

1. **Database Integration:** Considered using a database for storing and retrieving large volumes of payment records, but retained the existing input and processing structure to stay within the evaluation scope.

2. **Parallel Processing:** Considered processing independent payment records concurrently, but did not introduce it because the current evaluation did not establish a need for parallel execution.

3. **Advanced Performance Benchmarking:** Considered conducting large-scale performance tests, but prioritized functional correctness, bug fixes and the requested feature within the available evaluation time.

## Future Improvements

1. **Database Support:** Introduce persistent database storage to manage larger payment datasets.

2. **Performance Benchmarking:** Measure execution time and memory usage with larger datasets to identify actual bottlenecks.

3. **Scalable Processing:** Explore batch processing or parallel execution for handling high volumes of payment records.

4. **Audit Logging:** Maintain a history of exception status changes and reconciliation activities for better traceability.

5. **Automated Monitoring:** Introduce monitoring and alerts for critical payment discrepancies so finance teams can investigate them promptly.