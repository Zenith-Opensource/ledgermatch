from workflows import net, state, match
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS=[
 ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
 ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
 ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200'),
 ('notes','Investigation notes (optional)','Payment reference, note. Add one row per note.','')]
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
    tables=[('Follow-up exceptions',headers,[r for r in balances if r[-1]!='matched']),
            ('All payments',headers,balances),('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]
    breakdown=[]
    payment_index=0
    while payment_index < len(balances):
        payment_ref=balances[payment_index][0]
        line_index=0
        line_found=False
        payment_total=0
        while line_index < len(lines):
            line_id,line_ref,amount=lines[line_index]
            if normalized(line_ref)==payment_ref:
                breakdown.append((payment_ref,line_id,line_ref,amount))
                payment_total += amount
                line_found=True
            line_index += 1
        if line_found:
            breakdown.append((payment_ref,'TOTAL','',payment_total))
        else:
            breakdown.append((payment_ref,'No settlement lines','',0))
        payment_index += 1
    tables.append(('Settlement breakdown',['Payment','Settlement line','Reference','Amount (paise)'],breakdown))
    raw_notes=data.get('notes',[])
    if raw_notes:
        notes=parse(raw_notes,[str,str],'Investigation notes')
        tables.append(('Investigation notes',['Payment','Note'],[(r.strip(),note.strip()) for r,note in notes if note.strip()]))
    return tables
