# Optimizations

## Implemented

### 1. Efficient duplicate detection

In `net()`, I used a set to track processed event IDs.

Set membership checking takes O(1) average time, making duplicate detection efficient when processing multiple events.

### 2. Reference normalization

In `match()`, I normalize references before comparing them.

This avoids treating references with different capitalization, surrounding whitespace, or hyphen formatting as different payments.

### 3. Single-pass settlement calculation

The settlement rows are processed in one loop. Matching amounts are added to a running total instead of repeatedly searching through the rows.

### 4. Integer-based calculations

Payment amounts are handled as integer values in paise, avoiding floating-point precision issues.

## Considered but not implemented

I have not implemented additional performance optimizations because the assigned workflow functions are small and the current approach is straightforward.

## Future improvements

- Add an original summary dashboard to the browser application.
- Add filters for missing, short, matched, and excess settlements.
- Add more regression tests for boundary cases.
- Improve the browser interface and make results easier to understand.

No benchmark-based performance improvement has been claimed because I have not performed formal before-and-after measurements.