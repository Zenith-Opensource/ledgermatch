from workflows import net, state, match
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the ledger, classify refunds, and resolve every settlement exception.'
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
    if any(cap<=0 for _,cap,_ in refunds):
        raise ValueError('Refund review: capture must be positive')

    rows=[(ref,amount) for _,ref,amount in lines]
    payment_refs=[]
    for ref,_,_ in events:
        key=normalized(ref)
        if key not in payment_refs:
            payment_refs.append(key)

    balances=[]
    for ref in payment_refs:
        expected=net([(event_id,amount) for payment,event_id,amount in events if normalized(payment)==ref])
        settled=sum(amount for payment,amount in rows if normalized(payment)==ref)
        status=match(ref,expected,rows)
        balances.append((ref,expected,settled,expected-settled,status))

    seen=set()
    event_rows=[]
    for payment,event_id,amount in events:
        key=normalized(payment)
        expected=net([(eid,value) for ref,eid,value in events if normalized(ref)==key])
        duplicate='Duplicate' if event_id in seen else 'First'
        seen.add(event_id)
        event_rows.append((event_id,payment,amount,duplicate,expected))

    event_headers=['Event ID','Payment reference','Signed amount','Duplicate event','Net payment amount']
    balance_headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result']
    refund_rows=[(payment,state(capture,refund)) for payment,capture,refund in refunds]
    exception_rows=[]
    for ref,expected,settled,difference,status in balances:
        if status=='missing':
            outstanding=expected
            exception_rows.append((ref,'missing',outstanding,'Missing settlement'))
        elif status=='short':
            exception_rows.append((ref,'short',abs(difference),'Outstanding amount'))
        elif status=='excess':
            exception_rows.append((ref,'excess',abs(difference),'Excess payout'))

    total_expected=sum(row[1] for row in balances)
    total_settled=sum(row[2] for row in balances)
    matched=sum(1 for row in balances if row[4]=='matched')
    overview=[('Overview','Value',[
        ('Total payments',len(balances)),
        ('Total expected paise',total_expected),
        ('Total settled paise',total_settled),
        ('Matched payments',matched),
        ('Exceptions requiring attention',len(exception_rows))])]

    return overview + [
        ('Payment events',event_headers,event_rows),
        ('Refund review',['Payment','Refund state'],refund_rows),
        ('Reconciliation',balance_headers,balances),
        ('Exceptions',['Payment','Status','Outstanding/excess paise','Label'],exception_rows)
    ]
