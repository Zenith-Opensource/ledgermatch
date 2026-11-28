def net(events):
    IDs = set()
    total = 0
    for key, amount in events:
        if key not in IDs:
            IDs.add(key)
            total += amount
    return total

def state(capture, refund):
    if (refund < 0) or (refund > capture):
        return "invalid"
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"

def match(ref, expected, rows):
    norm_ref = ref.strip().replace("-", "").upper()
    matching = [amount for r, amount in rows if r.strip().replace("-", "").upper() == norm_ref]
    if not matching:
        return "missing"
    settled = sum(matching)
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
