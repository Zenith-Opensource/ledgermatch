
from workflows import net, state, match
from inputs import parse, whole

TITLE = 'LedgerMatch'
PROMPT = 'Close the campus shop ledger. Find the payout that still needs a follow-up.'

FIELDS = [
    ('events', 'Payment notifications',
     'Payment reference, event ID, signed amount (paise)',
     'A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
    ('settled', 'Settlement lines',
     'Line ID, payment reference, settled amount (paise)',
     'S-01,A,500\nS-02,A,500\nS-03,B,900'),
    ('refunds', 'Refund review',
     'Payment reference, amount captured, cumulative refund (paise)',
     'A,1000,0\nB,1000,200')
]


def normalized(value):
    return value.strip().replace('-', '').upper()


def evaluate(data):
    events = parse(data['events'], [str, str, int], 'Payment notifications')
    lines = parse(data['settled'], [str, str, int], 'Settlement lines')
    refunds = parse(data['refunds'], [str, whole, int], 'Refund review')

    if len({i for i, _, _ in lines}) != len(lines):
        raise ValueError('Settlement line IDs must be unique')

    if any(cap == 0 for _, cap, _ in refunds):
        raise ValueError('Refund review: capture must be positive')

    rows = [(ref, amount) for _, ref, amount in lines]
    balances = []

    for ref in dict.fromkeys(normalized(r) for r, _, _ in events):
        expected = net([
            (k, a) for r, k, a in events
            if normalized(r) == ref
        ])

        settled = sum(
            a for r, a in rows
            if normalized(r) == ref
        )

        balances.append((
            ref, expected, settled, expected - settled,
            match(ref, expected, rows)
        ))

    refund_states = {
        normalized(ref): state(capture, refund)
        for ref, capture, refund in refunds
    }

    headers = [
        'Payment', 'Expected (paise)', 'Settled (paise)',
        'Difference (paise)', 'Result'
    ]

    # Payment Exception Work Queue
    queue = []

    priority_order = {
        'Critical': 0,
        'High': 1,
        'Review': 2,
        'Normal': 3
    }

    for payment, expected, settled, difference, result in balances:
        refund_state = refund_states.get(payment, 'captured')

        priority = 'Normal'
        reasons = []

        if result == 'missing':
            priority = 'Critical'
            reasons.append('Settlement missing')

        elif result in ('short', 'excess'):
            priority = 'High'
            reasons.append('Settlement ' + result)

        if refund_state == 'invalid':
            priority = 'Critical'
            reasons.append('Invalid refund')

        elif refund_state == 'partial':
            if priority_order[priority] > priority_order['Review']:
                priority = 'Review'
            reasons.append('Partial refund')

        reason = '; '.join(reasons) if reasons else 'No exception'
        status = 'open' if priority != 'Normal' else 'cleared'

        queue.append((
            payment,
            expected,
            settled,
            result,
            refund_state,
            priority,
            reason,
            status
        ))

    queue.sort(key=lambda row: priority_order[row[5]])

    queue_headers = [
        'Payment', 'Expected (paise)', 'Settled (paise)',
        'Settlement result', 'Refund state',
        'Priority', 'Reason', 'Status'
    ]

    summary = [
        (
            priority,
            sum(1 for row in queue if row[5] == priority)
        )
        for priority in ('Critical', 'High', 'Review', 'Normal')
    ]

    return [
        (
            'Follow-up exceptions',
            headers,
            [r for r in balances if r[-1] != 'matched']
        ),
        ('All payments', headers, balances),
        (
            'Refund review',
            ['Payment', 'Refund state'],
            [(r, state(c, v)) for r, c, v in refunds]
        ),
        ('Payment Exception Work Queue', queue_headers, queue),
        ('Work Queue Summary', ['Priority', 'Count'], summary)
    ]
