def net(events):
    seen = set()
    total = 0

    for key, amount in events:
        if key not in seen:
            seen.add(key)
            total += amount

    return total

def state(capture, refund):
    if capture <= 0 or refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"

def match(ref, expected, rows):
    normalize = lambda value: value.strip().replace("-", "").lower()
    total = 0
    found = False

    for row_ref, amount in rows:
        if normalize(row_ref) == normalize(ref):
            found = True
            total += amount

    if not found:
        return "missing"
    if total < expected:
        return "short"
    if total > expected:
        return "excess"
    return "matched"
