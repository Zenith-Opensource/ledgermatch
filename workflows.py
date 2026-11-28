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
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"


def match(ref, expected, rows):
    normalized_ref = str(ref).strip().replace("-", "").upper()
    settled = 0
    found = False
    for row_ref, amount in rows:
        row_normalized = str(row_ref).strip().replace("-", "").upper()
        if row_normalized == normalized_ref:
            found = True
            settled += amount
    if not found:
        return "missing"
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
