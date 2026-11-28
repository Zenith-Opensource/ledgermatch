def net(events):
    seen_ids = set()
    total = 0
    for event_id, amount in events:
        if event_id in seen_ids:
            continue
        seen_ids.add(event_id)
        total += amount
    return total
def state(capture, refund):
    if capture <= 0 or refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund < capture:
        return "partial"
    return "refunded"
def _normalize_ref(ref: str) -> str:
    return ref.strip().replace("-", "").lower()


def match(ref, expected, rows):
    target = _normalize_ref(ref)
    matching_amounts = [amount for row_ref, amount in rows if _normalize_ref(row_ref) == target]
    if not matching_amounts:
        return "missing"
    settled = sum(matching_amounts)
    if settled == expected:
        return "matched"
    if settled < expected:
        return "short"
    return "excess"
