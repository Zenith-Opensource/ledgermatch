# def net(events):
#     return sum(amount for key,amount in events)

# def state(capture, refund):
#     return "refunded" if refund else "captured"

# def match(ref, expected, rows):
#     return "matched" if (ref,expected) in map(tuple,rows) else "missing"
# Bug 1- Duplicate Payment
def net(events):
    seen = set()
    total = 0
    for key, amount in events:
        if key in seen:
             continue
        seen.add(key)
        total += amount
    return total
# Bug2- Refund Classification
def state(capture, refund):
    if refund < 0 or refund > capture:
        return "invalid"
    if refund == 0:
        return "captured"
    if refund < capture:
        return "partial"
    return "refunded"
# Bug3- Settlement
def _norm(ref):
    return str(ref).strip().upper().replace("-","").replace(" ","")
def match(ref, expected, rows):
    target = _norm(ref)
    total = 0
    found = False
    for r_ref, r_amount in rows:
        if _norm(r_ref) == target:
            found = True
            total += r_amount
    if not found:
        return "missing"
    if total == expected:
            return "matched"
    if total < expected:
            return "short"
    return "excess"         
        
    
