def net(events):
    seen = set()
    total = 0

    for key, amount in events:
        if key not in seen:
            seen.add(key)
            total += amount

    return total


def normalized(reference):
    return reference.replace("-", "").strip().upper()

def state(captured, refund):
    if refund < 0 or refund > captured:
        return "invalid"

    elif refund == 0:
        return "captured"

    elif refund == captured:
        return "refunded"

    else:
        return "partial"



def match(ref, expected, rows):
    target = normalized(ref)
    found = False
    settled = 0

    for row_ref, amount in rows:
        if normalized(row_ref) == target:
            found = True
            settled += amount

    if not found:
        return "missing"

    elif settled == expected:
        return "matched"

    elif settled < expected:
        return "short"
    
    else:
        return "excess"
