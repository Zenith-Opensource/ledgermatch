def net(events):
    seen = set()
    total = 0
    for event_id, amount in events:
        if event_id in seen:
            continue
        seen.add(event_id)
        total += amount
    return total


def state(capture, refund):
    if refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund == capture:
        return "refunded"
    return "partial"


def normalize_ref(value):
    return str(value).strip().replace("-", "").upper()


def match(ref, expected, rows):
    target = normalize_ref(ref)
    amounts = [amount for row_ref, amount in rows
               if normalize_ref(row_ref) == target]
    if not amounts:
        return "missing"
    settled = sum(amounts)
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
