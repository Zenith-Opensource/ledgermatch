def net(events):
    event_IDs=set()
    total=0
    for event_id , amount in events:
        if event_id not in event_IDs:
            total=total + amount
            event_IDs.add(event_id)
    return total

def state(capture, refund):
    invalid=False
    ans="partial"
    if capture<=0 or refund<0 or refund>capture :
        invalid=True
    elif refund==0:
        ans="captured"
    elif refund==capture:
        ans= "refunded"
    return ans if not invalid else "invalid"


def match(ref, expected, rows):
    ref=ref.strip().upper().replace("-","")
    total=0
    found=False
    for reference, amount in rows:
        reference=reference.strip().upper().replace("-","")
        if reference==ref :
            total+=amount
            found=True 
    if not found:
        return "missing" 
    elif total==expected:
        return "matched"
    elif total<expected:
        return "short"
    else:
        return "excess"