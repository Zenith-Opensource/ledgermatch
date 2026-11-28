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

    ref = ref.strip().lower().replace("-", "")

    total = 0

    found = False

    for row_ref, amount in rows:

        row_ref = row_ref.strip().lower().replace("-", "")

        if row_ref == ref:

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
