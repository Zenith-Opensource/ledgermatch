# Optimizations

## 1. Track event IDs in one pass

With the default browser input, counting the repeated A-01 notification
once reduces A's expected amount from 2,000 to 1,000 paise. The loop makes
one pass through the events and needs space for one entry per unique ID.
A dictionary could also keep the first entry, but it would store amounts
we already add to the running total. The change was verified for correctness
with the same inputs before and after. No timing comparison was made.

## 2. Compare amounts directly

For a capture of 1,000, the same input of 200 now returns partial instead of
refunded. A percentage would require division and would add rounding
questions. Direct integer comparisons keep the four states easy to explain
and use constant space and a fixed number of comparisons.

## 3. Total matching rows in one pass

For A's two 500-paise rows, the old status was missing. With the expected
total corrected to 1,000, the new status is matched. The loop keeps only
a running total and a flag. Collecting all matching amounts in a list
would also work but would use more space. The browser and the matcher
share the same reference rules. If large inputs become common, an index
of settlements by reference could avoid repeated browser scans at the
cost of holding the index in memory. No speed improvement was measured.

## 4. Focus the review list

In the README example, the 300-paise differences now appear before the
100-paise difference. Search can reduce four payments to one or return
an empty list. The app uses the payment rows it already builds and sorts
only the exceptions. The filters reuse the existing reference format.
Each section uses the same row controls and keeps the existing
reconciliation code. We checked the displayed order and filter results.
No timing comparison
was made.
