from workflows import net, state, match
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS=[
 ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
 ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
 ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200')]
def normalized(value):
    return value.strip().replace('-','').upper()
def evaluate(data):
    events=parse(data['events'],[str,str,int],'Payment notifications')
    lines=parse(data['settled'],[str,str,int],'Settlement lines')
    refunds=parse(data['refunds'],[str,whole,int],'Refund review')
    if len({i for i,_,_ in lines})!=len(lines):
        raise ValueError('Settlement line IDs must be unique')
    if any(cap==0 for _,cap,_ in refunds):
        raise ValueError('Refund review: capture must be positive')
    rows=[(ref,amount) for _,ref,amount in lines]
    balances=[]
    for ref in dict.fromkeys(normalized(r) for r,_,_ in events):
        expected=net([(k,a) for r,k,a in events if normalized(r)==ref])
        settled=sum(a for r,a in rows if normalized(r)==ref)
        balances.append((ref,expected,settled,expected-settled,match(ref,expected,rows)))
    headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result']
    return [('Follow-up exceptions',headers,[r for r in balances if r[-1]!='matched']),
            ('All payments',headers,balances),('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]

def summarize(data):
    events=parse(data['events'],[str,str,int],'Payment notifications')
    lines=parse(data['settled'],[str,str,int],'Settlement lines')
    rows=[(ref,amount) for _,ref,amount in lines]

    seen_keys=set()
    duplicates=0
    for _,key,_ in events:
        if key in seen_keys:
            duplicates+=1
        else:
            seen_keys.add(key)

    total_expected=0
    total_settled=sum(a for _,a in rows)
    exceptions=0
    status_counts={'matched':0,'short':0,'excess':0,'missing':0}
    for ref in dict.fromkeys(normalized(r) for r,_,_ in events):
        expected=net([(k,a) for r,k,a in events if normalized(r)==ref])
        total_expected+=expected
        status=match(ref,expected,rows)
        status_counts[status]+=1
        if status!='matched':
            exceptions+=1

    total_payments=sum(status_counts.values())
    settled_pct=0
    if total_expected>0:
        settled_pct=max(0,min(100,round(total_settled*100/total_expected)))

    return {
        'total_expected':total_expected,
        'total_settled':total_settled,
        'net_difference':total_expected-total_settled,
        'exceptions':exceptions,
        'duplicates':duplicates,
        'status_counts':status_counts,
        'total_payments':total_payments,
        'settled_pct':settled_pct,
    }
