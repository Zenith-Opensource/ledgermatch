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

def norm(ref):
    return str(ref).strip().lower().replace("-", "")


def match(ref, expected, rows):
    target = norm(ref)
    found = []                      
    for r, amount in rows:          
        if norm(r) == target:       
            found.append(amount)    
    if not found:
        return "missing"
    paid = sum(found)
    if paid == expected:
        return "matched"
    return "short" if paid < expected else "excess"
