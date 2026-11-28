def net(events):
    seen = set()
    total = 0
    for event_id, amount in events:
        if event_id not in seen:
            seen.add(event_id)
            total += amount
    return total

def state(capture, refund):
    # approach :- explicit integer comparisons
    if capture <= 0 or refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"

def match(ref, expected, rows):
    def normalize(value):
        return str(value).strip().replace("-", "").upper()

    normalized_ref = normalize(ref)
    settled = 0
    found = False

    for row_ref, amount in map(tuple, rows):
        if normalize(row_ref) == normalized_ref:
            found = True
            settled += amount

    if not found:
        return "missing"
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
