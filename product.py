from workflows import match, net, normalized, state
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS = [
    (
        "events", "Payment notifications",
        ("Payment reference", "Event ID", "Signed amount (paise)"),
        "A,A-01,1000\nA,A-01,1000\nB,B-01,1000",
    ),
    (
        "settled", "Settlement lines",
        ("Line ID", "Payment reference", "Settled amount (paise)"),
        "S-01,A,500\nS-02,A,500\nS-03,B,900",
    ),
    (
        "refunds", "Refund review",
        ("Payment reference", "Amount captured (paise)", "Cumulative refund (paise)"),
        "A,1000,0\nB,1000,200",
    ),
]
def evaluate(data, *, reference="", status_filter="", amount=None):
    events=parse(data['events'],[str,str,int],'Payment notifications')
    lines=parse(data['settled'],[str,str,int],'Settlement lines')
    refunds=parse(data['refunds'],[str,whole,int],'Refund review')
    if len({i for i,_,_ in lines})!=len(lines):
        raise ValueError('Settlement line IDs must be unique')
    if any(cap==0 for _,cap,_ in refunds):
        raise ValueError('Refund review: capture must be positive')
    rows=[(ref,amount) for _,ref,amount in lines]
    balances=[]
    search = normalized(reference)
    for ref in dict.fromkeys(normalized(r) for r,_,_ in events):
        if search and search not in ref:
            continue
        expected=net([(k,a) for r,k,a in events if normalized(r)==ref])
        settled=sum(a for r,a in rows if normalized(r)==ref)
        status = match(ref, expected, rows)
        result = "excess payout" if status == "excess" else status
        difference = expected - settled
        if status_filter and result != status_filter:
            continue
        if amount is not None and amount not in (expected, settled, difference):
            continue
        balances.append((ref, expected, settled, difference, result))

    exceptions = [row for row in balances if row[-1] != "matched"]
    exceptions.sort(key=lambda row: abs(row[3]), reverse=True)
    headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result']
    return [('Follow-up exceptions',headers,exceptions),
            ('All payments',headers,balances),('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]
