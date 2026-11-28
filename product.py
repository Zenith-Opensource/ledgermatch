from workflows import net, state, match
from inputs import parse, whole

TITLE = 'LedgerMatch'
PROMPT = 'Close the campus shop ledger. Find the payout that still needs a follow-up.'

FIELDS = [
    ('events', 'Payment notifications', 'Payment reference, event ID, signed amount (paise)',
     'A,A-01,1000\nA,A-01,1000\nB,B-01,1000'),
    ('settled', 'Settlement lines', 'Line ID, payment reference, settled amount (paise)',
     'S-01,A,500\nS-02,A,500\nS-03,B,900\nS-04,B-ADJ,100'),
    ('refunds', 'Refund review', 'Payment reference, amount captured, cumulative refund (paise)',
     'A,1000,0\nB,1000,200'),
    ('notes', 'Reviewer follow-up notes (optional)', 'Payment reference, investigation note',
     'B,Check orphan line S-04 for remaining 100 paise')
]


def normalized(value):
    return value.strip().replace('-', '').upper()


def find_recovery_suggestion(diff, orphan_lines):
    """Suggest a recovery only when one orphan uniquely matches the shortfall."""
    if diff <= 0:
        return None
    candidates = [line for line in orphan_lines if line[2] == diff]
    if len(candidates) != 1:
        return None
    line_id, raw_ref, _ = candidates[0]
    return f"Auto-match candidate: Orphan line {line_id} ('{raw_ref.strip()}') covers exact {diff} paise shortfall"


def diagnose_discrepancy(status, expected, settled, settlement_count, has_refund_event, recovery_hint):
    gap = abs(expected - settled)
    if status == 'matched':
        return 'Balanced — no action required'
    if recovery_hint:
        return recovery_hint
    if status == 'missing':
        return 'Missing transfer — no settlement row received'
    if status == 'excess':
        if settlement_count > 1:
            return f'Excess payout by {gap} paise — verify duplicate settlement lines'
        return f'Excess payout by {gap} paise — gateway over-credited'
    if has_refund_event:
        return f'Short by {gap} paise — verify refund deduction or partial payout'
    return f'Short by {gap} paise — partial payout or gateway fee gap'


def parse_notes(note_rows):
    notes_by_ref = {}
    for idx, row in enumerate(note_rows, 1):
        if not row or all(not cell.strip() for cell in row):
            continue
        if len(row) != 2 or not row[0].strip() or not row[1].strip():
            raise ValueError(f'Reviewer follow-up notes, row {idx}: enter "Payment reference, note".')
        ref_key = normalized(row[0])
        note_text = row[1].strip()
        notes_by_ref[ref_key] = f"{notes_by_ref[ref_key]}; {note_text}" if ref_key in notes_by_ref else note_text
    return notes_by_ref


def evaluate(data):
    events = parse(data['events'], [str, str, int], 'Payment notifications')
    lines = parse(data['settled'], [str, str, int], 'Settlement lines')
    refunds = parse(data['refunds'], [str, whole, int], 'Refund review')
    notes_by_ref = parse_notes(data.get('notes', []))

    if len({i for i, _, _ in lines}) != len(lines):
        raise ValueError('Settlement line IDs must be unique')
    if any(cap == 0 for _, cap, _ in refunds):
        raise ValueError('Refund review: capture must be positive')

    known_event_refs = set(dict.fromkeys(normalized(r) for r, _, _ in events))
    orphan_lines = [
        (line_id.strip(), raw_ref, amount)
        for line_id, raw_ref, amount in lines
        if normalized(raw_ref) not in known_event_refs
    ]

    rows = [(ref, amount) for _, ref, amount in lines]
    balances = []

    for ref in dict.fromkeys(normalized(r) for r, _, _ in events):
        ref_events = [(k, a) for r, k, a in events if normalized(r) == ref]
        ref_settlements = [a for r, a in rows if normalized(r) == ref]
        expected = net(ref_events)
        settled = sum(ref_settlements)
        status = match(ref, expected, rows)
        diff = expected - settled
        has_refund_event = any(a < 0 for _, a in ref_events)
        diagnostic = diagnose_discrepancy(
            status, expected, settled, len(ref_settlements), has_refund_event, None
        )
        reviewer_note = notes_by_ref.get(ref, '—')
        balances.append((ref, expected, settled, diff, status, diagnostic, reviewer_note))

    shortfall_counts = {}
    for row in balances:
        if row[4] in ('short', 'missing') and row[3] > 0:
            shortfall_counts[row[3]] = shortfall_counts.get(row[3], 0) + 1

    for index, row in enumerate(balances):
        if (row[4] in ('short', 'missing') and row[3] > 0
                and shortfall_counts.get(row[3]) == 1):
            recovery_hint = find_recovery_suggestion(row[3], orphan_lines)
            if recovery_hint:
                updated_row = list(row)
                updated_row[5] = recovery_hint
                balances[index] = tuple(updated_row)

    exceptions = sorted(
        [r for r in balances if r[4] != 'matched'],
        key=lambda r: (-abs(r[3]), r[0])
    )

    orphan_rows = [
        (
            line_id,
            raw_ref.strip(),
            amount,
            'Unlinked bank payout — no matching payment notification',
            notes_by_ref.get(normalized(raw_ref), '—')
        )
        for line_id, raw_ref, amount in orphan_lines
    ]

    total_expected = sum(r[1] for r in balances)
    total_settled = sum(r[2] for r in balances if r[4] == 'matched')
    orphan_total = sum(r[2] for r in orphan_lines)
    summary_rows = [[
        len(balances),
        len(exceptions),
        len(orphan_rows),
        total_expected,
        total_settled,
        orphan_total
    ]]

    headers = [
        'Payment',
        'Expected (paise)',
        'Settled (paise)',
        'Difference (paise)',
        'Result',
        'Diagnostic & Recovery Hint',
        'Reviewer Note'
    ]
    summary_headers = [
        'Total Payments',
        'Open Exceptions',
        'Orphan Settlements',
        'Total Expected (paise)',
        'Matched Settled (paise)',
        'Unlinked Payouts (paise)'
    ]
    orphan_headers = [
        'Line ID',
        'Raw Reference',
        'Amount (paise)',
        'Alert',
        'Reviewer Note'
    ]

    return [
        ('Shift Handover Summary', summary_headers, summary_rows),
        ('Follow-up exceptions (Priority Ranked)', headers, exceptions),
        ('Orphan / Unlinked Settlements (Ghost Payouts)', orphan_headers, orphan_rows),
        ('All payments', headers, balances),
        ('Refund review', ['Payment', 'Refund state'], [(normalized(r), state(c, v)) for r, c, v in refunds])
    ]
