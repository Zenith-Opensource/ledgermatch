def net(events):
    seen = set()
    total = 0

    for key, amount in events:
        if key not in seen:
            total += amount
            seen.add(key)

    return total

def state(capture, refund):
    # A refund state only makes sense for a positive captured amount.
    if capture <= 0 or refund < 0 or refund > capture:
        return "invalid"
    elif refund == 0:
        return "captured"
    elif refund < capture:
        return "partial"
    else:
        return "refunded"

def match(ref, expected, rows):
    normalize = lambda value: value.strip().replace("-", "").lower()

    target = normalize(ref)

    total = sum(
        amount for row_ref, amount in rows
        if normalize(row_ref) == target
    )

    has_matching_row = any(
        normalize(row_ref) == target
        for row_ref, _ in rows
    )

    if not has_matching_row:
        return "missing"
    elif total == expected:
        return "matched"
    elif total < expected:
        return "short"
    else:
        return "excess"
