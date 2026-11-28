from workflows import net, state, match
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS=[
 ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
 ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
 ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200'),
 ('notes','Follow-up notes','Payment reference, follow-up note','B,Contact the payment provider about the short settlement')
]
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
    note_by_payment = {}
    for ref, note in notes:
        key = normalized(ref)
        if key in note_by_payment:
            raise ValueError('Only one follow-up note is allowed per payment')
        note_by_payment[key] = note
    balances=[]
    payment_refs = {normalized(r) for r, _, _ in events}
    if any(ref not in payment_refs for ref in note_by_payment):
        raise ValueError('Follow-up note references an unknown payment')
    for ref in dict.fromkeys(normalized(r) for r,_,_ in events):
        expected=net([(k,a) for r,k,a in events if normalized(r)==ref])
        settled=sum(a for r,a in rows if normalized(r)==ref)
        result = match(ref, expected, rows)
        note = note_by_payment.get(ref, '')
        balances.append((ref, expected, settled, expected-settled, result, note))
    headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result', 'Follow-up note']
    return [('Follow-up exceptions',headers,[r for r in balances if r[4]!='matched']),
            ('All payments',headers,balances),('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]