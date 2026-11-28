# Optimizations

## Implemented
I improved the reliability of the existing payment-checking system.

Duplicate payment notifications are now counted only once using a set.

Refund amounts are checked properly to avoid incorrect refund statuses.

Settlement references are cleaned before matching.

Multiple matching settlement rows are added together before comparing the total.

These changes help the system give more accurate results.

I have not measured any speed improvement, so I am not making any timing claims.

## Considered but not implemented
I focused on fixing the three main problems first instead of making unnecessary changes to other parts of the project.

## Future improvements
Add a feature to save notes for payments that need investigation.

Make the results easier to understand.

Add more test cases for unusual inputs.
