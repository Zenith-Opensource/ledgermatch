from workflows import net, state, match, normalized
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS=[
 ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
 ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
 ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200')]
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
        status = match(ref, expected, rows)
        result = 'excess payout' if status == 'excess' else status
        balances.append((ref,expected,settled,expected-settled,result))
    headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result']
    exceptions = sorted((row for row in balances if row[-1] != 'matched'),
                        key=lambda row: abs(row[3]), reverse=True)
    return [('Follow-up exceptions',headers,exceptions),
            ('All payments',headers,balances),('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]


def explain_payment(row):
    reference, expected, settled, difference, status = row
    summary = (f'Payment {reference}: expected {expected} paise, '
               f'settled {settled} paise, difference {difference} paise.')
    if status == 'missing':
        reason = 'No matching settlement record was found.'
    elif status == 'short':
        reason = f'The payout is short by {difference} paise.'
    elif status == 'excess payout':
        reason = f'The payout exceeds the expected amount by {-difference} paise.'
    else:
        reason = 'The settlement total matches the expected amount.'
    return f'{summary} {reason}'
