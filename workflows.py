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

    def norm(s):
        return s.strip().replace("-", "").upper()

    target = norm(ref)
    matching_rows = [amt for r, amt in rows if norm(r) == target]

    if not matching_rows:
        return "missing"

    settled = sum(matching_rows)
    if settled == expected:
        return "matched"
    elif settled < expected:
        return "short"
    else:
        return "excess"

