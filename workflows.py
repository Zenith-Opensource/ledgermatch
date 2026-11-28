def net(events):
    seen = set()
    total = 0
    for key, amount in events:
        if key in seen:
            continue
        seen.add(key)
        total += amount
    return total

def state(capture, refund):
    return "refunded" if refund else "captured"

def match(ref, expected, rows):
    return "matched" if (ref,expected) in map(tuple,rows) else "missing"
