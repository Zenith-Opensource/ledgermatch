from workflows import net, state, match
from inputs import parse, whole

TITLE = 'LedgerMatch'
PROMPT = 'Close the campus shop ledger. Find the payout that still needs a follow-up.'

FIELDS = [
    (
        'events',
        'Payment notifications',
        'Payment reference, event ID, signed amount (paise)',
        'A,A-01,1000\nA,A-01,1000\nB,B-01,1000',
    ),
    (
        'settled',
        'Settlement lines',
        'Line ID, payment reference, settled amount (paise)',
        'S-01,A,500\nS-02,A,500\nS-03,B,900',
    ),
    (
        'refunds',
        'Refund review',
        'Payment reference, amount captured, cumulative refund (paise)',
        'A,1000,0\nB,1000,200',
    ),
]


def normalized(value):
    return value.strip().replace('-', '').upper()


def evaluate(data):
    events = parse(data['events'], [str, str, int], 'Payment notifications')
    lines = parse(data['settled'], [str, str, int], 'Settlement lines')
    refunds = parse(data['refunds'], [str, whole, int], 'Refund review')

    if len({line_id for line_id, _, _ in lines}) != len(lines):
        raise ValueError('Settlement line IDs must be unique')

    if any(capture <= 0 for _, capture, _ in refunds):
        raise ValueError('Refund review: capture must be positive')

    event_refs = {
        normalized(reference): reference.strip()
        for reference, _, _ in events
    }
    all_refs = list(event_refs)

    for _, reference, _ in lines:
        key = normalized(reference)
        if key not in event_refs:
            all_refs.append(key)

    balances = []

    for key in all_refs:
        display_ref = event_refs.get(key, key)
        expected = net([
            (event_id, amount)
            for reference, event_id, amount in events
            if normalized(reference) == key
        ])
        matching_rows = [
            (reference, amount)
            for _, reference, amount in lines
            if normalized(reference) == key
        ]
        settled = sum(amount for _, amount in matching_rows)
        result = match(display_ref, expected, matching_rows)

        balances.append((
            display_ref,
            expected,
            settled,
            expected - settled,
            result,
        ))

    headers = [
        'Payment',
        'Expected (paise)',
        'Settled (paise)',
        'Difference (paise)',
        'Result',
    ]

    return [
        (
            'Follow-up exceptions',
            headers,
            [row for row in balances if row[-1] != 'matched'],
        ),
        ('All payments', headers, balances),
        (
            'Refund review',
            ['Payment', 'Refund state'],
            [
                (reference, state(capture, refund))
                for reference, capture, refund in refunds
            ],
        ),
    ]