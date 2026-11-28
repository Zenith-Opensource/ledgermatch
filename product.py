from workflows import net, state, match
from inputs import parse,whole
TITLE='LedgerMatch'
PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
FIELDS=[
 ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
 ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
 ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200'),
 ('notes','Follow-up notes','Payment reference, note (optional)','B,Asked bank on Monday - waiting for reply')]
def normalized(value):
    return value.strip().replace('-','').upper()
MAX_NOTE = 200


def label(result):
    return 'excess payout' if result == 'excess' else result

def parse_notes(text, known_refs):
    notes = {}
    rows = []
    if isinstance(text, (list, tuple)):
        for item in text:
            if isinstance(item, (list, tuple)):
                if not item:
                    continue
                rows.append((str(item[0]), ','.join(str(x) for x in item[1:])))
            elif str(item).strip():
                ref, _, note = str(item).partition(',')
                rows.append((ref, note))
    else:
        for line in (text or '').splitlines():
            if line.strip():
                ref, _, note = line.partition(',')
                rows.append((ref, note))
    for ref, note in rows:
        note = note.strip()
        if not note:
            raise ValueError('Follow-up notes: use "reference, note" on each line')
        if len(note) > MAX_NOTE:
            raise ValueError('Follow-up notes: a note is longer than %d characters' % MAX_NOTE)
        key = normalized(ref)
        if key not in known_refs:
            raise ValueError('Follow-up notes: unknown payment ' + ref.strip())
        notes.setdefault(key, []).append(note)
    return {k: ' | '.join(v) for k, v in notes.items()}


def evaluate(data):
    events=parse(data['events'],[str,str,int],'Payment notifications')
    lines=parse(data['settled'],[str,str,int],'Settlement lines')
    refunds=parse(data['refunds'],[str,whole,int],'Refund review')
    if len({i for i,_,_ in lines})!=len(lines):
        raise ValueError('Settlement line IDs must be unique')
    if any(cap==0 for _,cap,_ in refunds):
        raise ValueError('Refund review: capture must be positive')
    rows=[(ref,amount) for _,ref,amount in lines]
    refs=list(dict.fromkeys(normalized(r) for r,_,_ in events))
    notes=parse_notes(data.get('notes',''), set(refs))
    balances=[]
    for ref in refs:
        expected=net([(k,a) for r,k,a in events if normalized(r)==ref])
        settled=sum(a for r,a in rows if normalized(r)==ref)
        balances.append((ref,expected,settled,expected-settled,label(match(ref,expected,rows)),notes.get(ref,'')))
    headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result','Follow-up note']
    exceptions=[r for r in balances if r[4]!='matched']
    return [('Follow-up exceptions',headers,exceptions),
            ('All payments',headers,balances),
            ('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]
