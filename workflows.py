"""LedgerMatch workflow calculations."""


def net(events):
    """Sum signed amounts, counting each event ID only once."""
    seen = set()
    total = 0
    for event_id, amount in events:
        if event_id not in seen:
            seen.add(event_id)
            total += amount
    return total


def state(capture, refund):
    """Classify a cumulative refund against a positive capture."""
    if capture <= 0 or refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"


def normalize_reference(reference):
    """Ignore outer whitespace, hyphens and case in payment references."""
    return reference.strip().replace("-", "").casefold()


def match(ref, expected, rows):
    """Return the reconciliation status for settlement rows matching ref."""
    normalized_ref = normalize_reference(ref)
    matching_rows = [amount for row_ref, amount in rows
                     if normalize_reference(row_ref) == normalized_ref]
    if not matching_rows:
        return "missing"
    settled = sum(matching_rows)
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
