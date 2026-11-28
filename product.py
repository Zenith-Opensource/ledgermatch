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
from datetime import datetime, timezone
from pathlib import Path


AUDIT_FILE = Path(__file__).with_name("audit_log.txt")


def evaluate_with_audit(data, record_audit=False):
    # Use the existing function to calculate the payment and refund results.
    tables = evaluate(data)

    # The second table contains all payment results.
    all_payments = tables[1][2]

    # The third table contains refund results.
    refund_rows = tables[2][2]

    statuses = [row[-1] for row in all_payments]

    # Save a record only when the reviewer submits the form.
    if record_audit:
        record = [
            datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
            str(len(all_payments)),
            str(statuses.count("matched")),
            str(statuses.count("short")),
            str(statuses.count("excess")),
            str(statuses.count("missing")),
            str(len(refund_rows)),
        ]

        with AUDIT_FILE.open("a", encoding="utf-8") as file:
            file.write("|".join(record) + "\n")

    # Read and display the latest 10 audit records.
    history = []

    if AUDIT_FILE.exists():
        lines = AUDIT_FILE.read_text(encoding="utf-8").splitlines()[-10:]

        for line in reversed(lines):
            columns = line.split("|")
            if len(columns) == 7:
                history.append(tuple(columns))

    audit_headers = [
        "Time (UTC)",
        "Payments",
        "Matched",
        "Short",
        "Excess",
        "Missing",
        "Refunds reviewed",
    ]

    tables.append(("Audit trail (recent runs)", audit_headers, history))

    return tables