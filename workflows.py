def net(events):
    seen = set()
    total = 0
    for event_id, amount in events:
        if event_id in seen:
            continue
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
    return "matched" if (ref,expected) in map(tuple,rows) else "missing"
