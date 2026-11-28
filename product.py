# from workflows import net, state, match

# # from inputs import parse,whole
# TITLE='LedgerMatch'
# PROMPT='Close the campus shop ledger. Find the payout that still needs a follow-up.'
# FIELDS=[
#  ('events','Payment notifications','Payment reference, event ID, signed amount (paise)','A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
#  ('settled','Settlement lines','Line ID, payment reference, settled amount (paise)','S-01,A,500\nS-02,A,500\nS-03,B,900'),
#  ('refunds','Refund review','Payment reference, amount captured, cumulative refund (paise)','A,1000,0\nB,1000,200')]
# def normalized(value):
#     return value.strip().replace('-','').upper()
# def evaluate(data):
#     events=parse(data['events'],[str,str,int],'Payment notifications')
#     lines=parse(data['settled'],[str,str,int],'Settlement lines')
#     refunds=parse(data['refunds'],[str,whole,int],'Refund review')
#     if len({i for i,_,_ in lines})!=len(lines):
#         raise ValueError('Settlement line IDs must be unique')
#     if any(cap==0 for _,cap,_ in refunds):
#         raise ValueError('Refund review: capture must be positive')
#     rows=[(ref,amount) for _,ref,amount in lines]
#     balances=[]
#     for ref in dict.fromkeys(normalized(r) for r,_,_ in events):
#         expected=net([(k,a) for r,k,a in events if normalized(r)==ref])
#         settled=sum(a for r,a in rows if normalized(r)==ref)
#         balances.append((ref,expected,settled,expected-settled,match(ref,expected,rows)))
#     headers=['Payment','Expected (paise)','Settled (paise)','Difference (paise)','Result']
#     return [('Follow-up exceptions',headers,[r for r in balances if r[-1]!='matched']),
#             ('All payments',headers,balances),('Refund review',['Payment','Refund state'],[(r,state(c,v)) for r,c,v in refunds])]

# Extra Feature: Reconciliation Summary
from workflows import net, state, match

TITLE = "LedgerMatch — Payment reconciliation"
PROMPT = "Set the expected amount and settled amount for one order and check the verdict. Then run with the demo data."
FIELDS = [
    ("expected", "Expected", "Expected amount, one per line", "100\n200"),
    ("settled", "Settled", "Settled amount, one per line", "100\n150"),
    ("capture", "Capture", "Capture amount, one per line", "100\n200"),
    ("refund", "Refund", "Refund amount, one per line", "0\n0"),
]

def _num(v):
    try:
        return float(v)
    except Exception:
        return 0

def _get(row, key):
    if isinstance(row, dict):
        return row.get(key, "")
    return ""

def evaluate(rows_or_datasets):
    if isinstance(rows_or_datasets, dict):
        datasets = rows_or_datasets
        def col(key):
            out = []
            for r in datasets.get(key, []):
                if isinstance(r, (list, tuple)):
                    out.append(r[0] if r else "")
                else:
                    out.append(str(r))
            return out
        exps = col("expected")
        sett = col("settled")
        caps = col("capture")
        refs = col("refund")
        n = max(len(exps), len(sett), len(caps), len(refs), 1)
        rows = []
        for i in range(n):
            rows.append({
                "ref": f"R{i+1}",
                "expected": exps[i] if i < len(exps) else "0",
                "settled": sett[i] if i < len(sett) else "0",
                "capture": caps[i] if i < len(caps) else "0",
                "refund": refs[i] if i < len(refs) else "0",
            })
    else:
        rows = rows_or_datasets

    balances = [["Ref", "Expected", "Settled", "Settlement"]]
    follow_up = [["Ref", "Expected", "Settled", "Action"]]
    refund_review = [["Capture", "Refund", "State"]]
    seen = set()

    for row in rows:
        if isinstance(row, str):
            continue
        ref = _get(row, "ref")
        exp = _num(_get(row, "expected"))
        settled = _num(_get(row, "settled"))
        cap = _num(_get(row, "capture"))
        ref_amt = _num(_get(row, "refund"))

        st = match(ref, exp, [( _get(r, "ref"), _num(_get(r, "settled"))) for r in rows if isinstance(r, dict)])
        balances.append([ref, exp, settled, st])
        if st != "matched":
            follow_up.append([ref, exp, settled, st])

        key = (ref, cap, ref_amt)
        if key in seen:
            continue
        seen.add(key)
        refund_review.append([cap, ref_amt, state(cap, ref_amt)])

    data = balances[1:]
    total_expected = sum(r[1] for r in data)
    total_settled = sum(r[2] for r in data)
    summary = [
        ["Metric", "Count / Amount"],
        ["Total expected", total_expected],
        ["Total settled", total_settled],
        ["Difference (settled - expected)", total_settled - total_expected],
        ["Missing", sum(1 for r in data if r[3] == "missing")],
        ["Short", sum(1 for r in data if r[3] == "short")],
        ["Excess", sum(1 for r in data if r[3] == "excess")],
        ["Matched", sum(1 for r in data if r[3] == "matched")],
    ]

    return [
        ("Balances", balances[0], balances[1:]),
        ("Follow-up", follow_up[0], follow_up[1:]),
        ("Refund Review", refund_review[0], refund_review[1:]),
        ("Reconciliation Summary", summary[0], summary[1:]),
    ]