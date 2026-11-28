def normalized(value):
    return value.strip().replace('-','').upper()

def net(events):
    # return sum(amount for amount in events if key in event_ids)
    event_ids = set()
    total = 0
    for key,amount in events:
        if key not in event_ids:
            total += amount
        event_ids.add(key)
    return total

def state(capture, refund):
    # return "refunded" if refund else "captured"
    if capture <= 0 or refund > capture or refund < 0:
        return "invalid"
    elif refund == capture:
        return "refunded"
    elif refund == 0:
        return "captured"
    else:
        return "partial"
    
def match(ref, expected, rows):
    total = 0
    found = False
    for id,amount in rows:
        id = normalized(id)
        if id == normalized(ref):
            total += amount
            found = True
    if not found:
        return "missing"
    elif total == expected:
        return "matched"
    elif total < expected:
        return "short"
    else:
        return "excess"
    
    #return "matched" if (ref,expected) in map(tuple,rows) else "missing"

