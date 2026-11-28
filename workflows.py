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


def _normalize(value):
    return value.strip().replace("-", "").lower()


def match(ref, expected, rows):
    target = _normalize(ref)

    found = False
    total = 0
    for row_ref, amount in rows:
        if _normalize(row_ref) == target:
            found = True
            total += amount

    if not found:
        return "missing"
    elif total == expected:
        return "matched"
    elif total < expected:
        return "short"
    else:
        return "excess"
