def net(events):
    total = 0
    occured = set()
    for key, amount in events:
        if key not in occured:
            total += amount
            occured.add(key)
    return total
    # return sum(amount for key,amount in events)

def state(capture, refund):
    return "refunded" if refund else "captured"

def match(ref, expected, rows):
    return "matched" if (ref,expected) in map(tuple,rows) else "missing"
