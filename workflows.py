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
def match(ref, expected, rows):
    ref = ref.replace("-", "").replace(" ", "").lower()
    matching_rows = [amount for r, amount in rows if r.replace("-", "").replace(" ", "").lower() == ref]
    if not matching_rows:
        return "missing"
    settled = sum(matching_rows)
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
    
