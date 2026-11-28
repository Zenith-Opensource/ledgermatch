# def net(events):
#     return sum(amount for key,amount in events)


def net(events):
    seen_ids = set()
    total = 0
    for event_id, amount in events:
        if event_id in seen_ids:
            continue
        seen_ids.add(event_id)
        total += amount
    return total

# def state(capture, refund):
#     return "refunded" if refund else "captured"


def state(capture, refund):
    if refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"


def normalized(reference):
    return reference.replace("-", "").strip().upper()


# def match(ref, expected, rows):
#     return "matched" if (ref,expected) in map(tuple,rows) else "missing"

def match(ref, expected, rows):
    ref = normalized(ref)
    found = False
    settled = 0
    for row_ref, amount in rows:
        if normalized(row_ref) == ref:
            found = True
            settled += amount
    if not found:
        return "missing"
    if settled == expected:
        return "matched"
    elif settled < expected:
        return "short"
    else:
        return "excess"