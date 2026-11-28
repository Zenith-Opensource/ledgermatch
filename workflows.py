# problem 1 solving same id issue
def net(events):
    s = set()
    total=0
    for id,amount in events:
        if id not in s:
            total+=amount
            s.add(id)
    return total

#problem 2 solving refund status
def state(capture, refund):
    if refund<0 or refund>capture:
        return "invalid"
    elif refund == 0:
        return "captured"
    elif refund==capture:
        return "refunded"
    else:
        return "partial"

#problem 3 Verify Regression tests and evidence
def match(ref, expected, rows):
    ref=ref.strip().upper().replace("-","")
    total = 0
    flag=False

    for r,amount in rows:
        r=r.strip().upper().replace("-","")
        if r == ref:
            total+=amount
            flag=True
    if flag==False:
        return "missing"
    elif total == expected:
        return "matched"
    elif total<expected:
        return "short"
    else:
        return "excess"

# original feature for payment priority
def priority(amount):
    if amount <= 0:
        return "No action"
    elif amount < 500:
        return "Low"
    elif amount < 1000:
        return "Medium"
    else:
        return "High"