def net(events):
    seen = set()
    total = 0
    for event_id, amount in events:
        if event_id not in seen:
            seen.add(event_id)
            total += amount
    return total

def state(capture, refund):
    return "refunded" if refund else "captured"

def match(ref, expected, rows):
    return "matched" if (ref,expected) in map(tuple,rows) else "missing"
