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
    norm = lambda value: value.strip().replace("-", "").upper()
    matching = [amount for row_ref, amount in rows if norm(row_ref) == norm(ref)]
    if not matching:
        return "missing"
    actual = sum(matching)
    if actual == expected:
        return "matched"
    if actual < expected:
        return "short"
    return "excess"
