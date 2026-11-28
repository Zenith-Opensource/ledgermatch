def net(events):
    seen = set()
    total = 0

    for event_id, amount in events:
        if event_id not in seen:
            seen.add(event_id)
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
    normalized_ref = ref.strip().replace("-", "").casefold()

    actual = 0
    found = False

    for row_ref, amount in rows:
        normalized_row_ref = row_ref.strip().replace("-", "").casefold()

        if normalized_row_ref == normalized_ref:
            actual += amount
            found = True

    if not found:
        return "missing"

    elif actual == expected:
        return "matched"

    elif actual < expected:
        return "short"

    else:
        return "excess"


