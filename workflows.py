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
    if refund < 0 or refund > capture:
        return "invalid"

    elif refund == 0:
        return "captured"

    elif refund == capture:
        return "refunded"

    else:
        return "partial"
    

def match(ref, expected, rows):
    return "matched" if (ref,expected) in map(tuple,rows) else "missing"
