# Challenges

## Challenge: Distinguishing duplicate notifications from separate settlement rows
Repeated notifications with the same event ID should count once, but separate settlement rows must all count, even when their amounts are equal. The workflows use event IDs to identify duplicate notifications and total all matching settlement rows.

## Edge cases considered
- Different event IDs with equal amounts are counted separately.
- A refund of zero is captured; a partial refund is partial; a full refund is refunded.
- Negative or excessive refunds are invalid.
- Settlement references can differ in case, hyphens, or outer spaces.
- No matching settlement row is missing, while multiple matching rows are added together.

## Next improvement
The local audit log is useful for a classroom demo, but it is not tamper-proof or a formal compliance system.