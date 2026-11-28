def net(events):
    seen = set()
    total = 0

    for key, amount in events:
        if key not in seen:
            seen.add(key)
            total += amount

    return total
def state(capture, refund):
    if refund < 0 or refund > capture:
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

    if total == 0:
        return "missing"
    elif total == expected:
        return "matched"
    elif total < expected:
        return "short"
    else:
        return "excess"