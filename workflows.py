def net(events):
    total = 0
    occured = set()
    for key, amount in events:
        if key not in occured:
            total += amount
            occured.add(key)
    return total

def state(capture, refund):
    if refund<0 or refund>capture:
        return "invalid"
    elif refund==0:
        return "captured"
    elif capture == refund:
        return "refunded"
    else:
        return "partial"

def match(ref, expected, rows):
    return "matched" if (ref,expected) in map(tuple,rows) else "missing"
