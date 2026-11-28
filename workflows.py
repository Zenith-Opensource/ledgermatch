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
    ref = ref.strip().replace("-", "").lower()
    total = 0
    found = False
    for i in range(len(rows)):
        total += rows[i][1]
        if rows[i][0].strip().replace("-", "").lower() == ref:
            found = True
    if found == False:
        return "missing"
    elif expected == total:
        return "matched"
    elif expected > total:
        return "short"
    else:
        return "excess"