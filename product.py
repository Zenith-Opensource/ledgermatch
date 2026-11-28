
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
     'A,1000,0\nB,1000,200'),

    ('notes', 'Payment follow-up notes',
     'Payment reference, follow-up note',
     'B,Contact the gateway to verify the missing amount')
]


def normalized(value):
    return value.strip().replace('-', '').upper()


def evaluate(data):
    events = parse(data['events'], [str, str, int], 'Payment notifications')
    lines = parse(data['settled'], [str, str, int], 'Settlement lines')
    refunds = parse(data['refunds'], [str, whole, int], 'Refund review')

    # Notes are optional. An empty notes field means no notes.
    notes = parse(data.get('notes', []), [str, str], 'Payment follow-up notes')

    if len({i for i, _, _ in lines}) != len(lines):
        raise ValueError('Settlement line IDs must be unique')

    if any(cap == 0 for _, cap, _ in refunds):
        raise ValueError('Refund review: capture must be positive')

    notes_by_ref = {}

    for ref, note in notes:
        key = normalized(ref)

        if key in notes_by_ref:
            raise ValueError('Only one follow-up note is allowed per payment')

        notes_by_ref[key] = note

    payment_refs = {normalized(ref) for ref, _, _ in events}

    for ref in notes_by_ref:
        if ref not in payment_refs:
            raise ValueError('Follow-up note refers to an unknown payment')

    rows = [(ref, amount) for _, ref, amount in lines]
    balances = []

    for ref in dict.fromkeys(normalized(r) for r, _, _ in events):
        expected = net([
            (k, a) for r, k, a in events
            if normalized(r) == ref
        ])

        settled = sum(
            amount for row_ref, amount in rows
            if normalized(row_ref) == ref
        )

        result = match(ref, expected, rows)
        note = notes_by_ref.get(ref, '')

        balances.append((
            ref, expected, settled, expected - settled, result, note
        ))

    headers = [
        'Payment',
        'Expected (paise)',
        'Settled (paise)',
        'Difference (paise)',
        'Result',
        'Follow-up note'
    ]

    return [
        ('Follow-up exceptions', headers,
         [r for r in balances if r[4] != 'matched']),

        ('All payments', headers, balances),

        ('Refund review', ['Payment', 'Refund state'],
         [(r, state(c, v)) for r, c, v in refunds])
    ]
