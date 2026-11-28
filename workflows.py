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
    elif refund == capture:
        return "refunded"
    else:
        return "partial"


def match(ref, expected, rows):
    normalized_ref = ref.strip().lower().replace("-", "")

    total = 0
    found = False
    i = 0

    while i < len(rows):
        row_ref, amount = rows[i]

        normalized_row_ref = row_ref.strip().lower().replace("-", "")

        if normalized_row_ref == normalized_ref:
            total += amount
            found = True

        i += 1

    if not found:
        return "missing"
    elif total == expected:
        return "matched"
    elif total < expected:
        return "short"
    else:
        return "excess"
