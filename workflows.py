def normalize(value):
    return value.strip().replace('-','').upper()

def net(events):
    # return sum(amount for key,amount in events)
    IDs = set()
    total = 0

    for key, amount in events:
        if key in IDs:
            continue
        else:
            IDs.add(key)
            total = total + amount

    return total

def state(capture, refund):
    # return "refunded" if refund else "captured"
    if refund==0:
        return "captured"
    elif refund==capture:
        return "refunded"
    elif refund>0 and refund<capture:
        return "partial"
    else:
        return "invalid"

def match(ref, expected, rows):
    # return "matched" if (ref,expected) in map(tuple,rows) else "missing"
    sum = 0
    found = False
    for id, amount in rows:
        id = normalize(id)
        if id == normalize(ref):
            found = True
            sum = sum+ amount
    if not found:
        return "missing"
    elif sum == expected:
        return "matched"
    elif sum<expected:
        return "short"
    else:
        return "excess"