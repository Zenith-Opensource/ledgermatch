def net(events):
    total = 0
    seen = set()
    for key,amount in events:
        if key not in seen:
            seen.add(key)
            total += amount
    return total

def state(capture, refund):
    if refund < 0 or capture-refund<0:
        return "invalid"
    elif refund == 0:
        return "captured"
    elif refund == capture:
        return "refunded"
    else:
        return "partial"

def match(ref, expected, rows):
    total = 0
    found = False

    loweredRef = ref.strip().replace("-", "").lower()

    for row in rows:
        r = row[0].strip()
        loweredR = r.replace("-", "").lower()

        if loweredR == loweredRef:
            found = True
            total += row[1]

    if not found:
        return "missing"
    if total == expected:
        return "matched"
    elif total > expected:
        return "excess"
    else:
        return "short"
