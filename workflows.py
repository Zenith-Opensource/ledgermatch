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
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"


def _norm(ref):
    return str(ref).strip().replace("-", "").lower()

def match(ref, expected, rows):
    target = _norm(ref)
    paid = [amt for r, amt in rows if _norm(r) == target]
    if not paid:
        return "missing"
    total = sum(paid)
    if total == expected:
        return "matched"
    if total < expected:
        return "short"
    return "excess"
    