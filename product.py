from workflows import net, state, match
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS=[
 ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
 ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
 ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200'),
 ('notes','Follow-up notes','Payment reference, note (quote notes containing commas)','B,"Contact the bank about the outstanding payout"')]
def normalized(value):
    return value.strip().replace('-','').upper()
def evaluate(data):
    events=parse(data['events'],[str,str,int],'Payment notifications')
    lines=parse(data['settled'],[str,str,int],'Settlement lines')
    refunds=parse(data['refunds'],[str,whole,int],'Refund review')
    notes=parse(data['notes'],[str,str],'Follow-up notes')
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
    known_payments={ref for ref,_,_,_,_ in balances}
    seen_notes=set()
    for ref,note in notes:
        key=normalized(ref)
        if key not in known_payments:
            raise ValueError(f'Follow-up notes: unknown payment reference {ref!r}')
        if key in seen_notes:
            raise ValueError(f'Follow-up notes: only one note per payment is allowed ({ref})')
        if not note.strip():
            raise ValueError('Follow-up notes: note cannot be empty')
        seen_notes.add(key)

    headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result']
    statuses=('matched','short','excess','missing')
    summary=[(status,
              sum(1 for row in balances if row[-1]==status),
              sum(row[3] for row in balances if row[-1]==status))
             for status in statuses]
    summary.append(('total',len(balances),sum(row[3] for row in balances)))
    return [('Reconciliation summary',['Result','Payments','Net difference (paise)'],summary),
            ('Follow-up exceptions',headers,[r for r in balances if r[-1]!='matched']),
            ('All payments',headers,balances),
            ('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds]),
            ('Reviewer follow-up notes',['Payment','Note'],notes)]
