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

def _as_rows(items, converters, label):
    if not items:
        return []
    first = items[0]
    if isinstance(first, (tuple, list)) and len(first) == len(converters) and isinstance(first[-1], int):
        return items
    return parse(items, converters, label)

def investigate(data, target_ref=None):
    """Deep-dive investigation helper for a specific payment reference.
    Reuses existing workflows.net, workflows.state, and workflows.match logic.
    """
    if not data or not data.get('events'):
        return {
            'target_ref': str(target_ref or ''),
            'available_refs': [],
            'status': 'empty',
            'found': False,
            'summary': {'captured': 0, 'refunds': 0, 'expected': 0, 'settled': 0, 'difference': 0},
            'sequence': [],
            'explanation': 'No payment notification data available to investigate.'
        }

    try:
        events = _as_rows(data.get('events', []), [str, str, int], 'Payment notifications')
        lines = _as_rows(data.get('settled', []), [str, str, int], 'Settlement lines')
        refunds = _as_rows(data.get('refunds', []), [str, whole, int], 'Refund review')
    except Exception as exc:
        return {
            'target_ref': str(target_ref or ''),
            'available_refs': [],
            'status': 'error',
            'found': False,
            'summary': {'captured': 0, 'refunds': 0, 'expected': 0, 'settled': 0, 'difference': 0},
            'sequence': [],
            'explanation': f'Invalid input data format: {exc}'
        }

    available_refs = list(dict.fromkeys(normalized(r) for r, _, _ in events))
    if not available_refs:
        return {
            'target_ref': str(target_ref or ''),
            'available_refs': [],
            'status': 'empty',
            'found': False,
            'summary': {'captured': 0, 'refunds': 0, 'expected': 0, 'settled': 0, 'difference': 0},
            'sequence': [],
            'explanation': 'No payment references found in notification data.'
        }

    if target_ref is None or str(target_ref).strip() == '':
        norm_target = available_refs[0]
    else:
        norm_target = normalized(str(target_ref))

    if norm_target not in available_refs:
        return {
            'target_ref': str(target_ref),
            'available_refs': available_refs,
            'status': 'unknown_reference',
            'found': False,
            'summary': {'captured': 0, 'refunds': 0, 'expected': 0, 'settled': 0, 'difference': 0},
            'sequence': [],
            'explanation': f"Payment reference '{target_ref}' was not found in payment notifications. Available references: {', '.join(available_refs)}."
        }

    # Trace chronological event sequence preserving input order
    matching_events = [(event_id, amount) for r, event_id, amount in events if normalized(r) == norm_target]
    seen_event_ids = set()
    sequence = []
    captured_paise = 0
    refunds_paise = 0

    for event_id, amount in matching_events:
        if event_id in seen_event_ids:
            sequence.append({
                'type': 'duplicate_ignored',
                'id': event_id,
                'amount': amount,
                'description': f"Duplicate notification for event '{event_id}' ({amount} paise) - IGNORED per deduplication contract"
            })
        else:
            seen_event_ids.add(event_id)
            if amount >= 0:
                captured_paise += amount
                sequence.append({
                    'type': 'capture',
                    'id': event_id,
                    'amount': amount,
                    'description': f"Payment capture notification '{event_id}': +{amount} paise"
                })
            else:
                refunds_paise += abs(amount)
                sequence.append({
                    'type': 'refund',
                    'id': event_id,
                    'amount': amount,
                    'description': f"Refund notification '{event_id}': {amount} paise"
                })

    # Expected net amount calculated by verified net() workflow
    expected = net(matching_events)

    # Trace settlement rows (distinct line IDs, preserves identical amounts)
    matching_lines = [(line_id, amount) for line_id, r, amount in lines if normalized(r) == norm_target]
    for line_id, amount in matching_lines:
        sequence.append({
            'type': 'settlement',
            'id': line_id,
            'amount': amount,
            'description': f"Settlement payout line '{line_id}': +{amount} paise"
        })

    settled = sum(amount for _, amount in matching_lines)
    all_settlement_rows = [(r, amount) for _, r, amount in lines]
    rec_status = match(norm_target, expected, all_settlement_rows)
    difference = expected - settled

    sequence.append({
        'type': 'reconciliation',
        'status': rec_status,
        'difference': difference,
        'description': f"Reconciliation result: {rec_status.upper()} (Difference: {difference} paise)"
    })

    # Deterministic explanation
    dup_count = sum(1 for e in sequence if e['type'] == 'duplicate_ignored')
    dup_str = f" (after ignoring {dup_count} duplicate event notification{'s' if dup_count != 1 else ''})" if dup_count else ""
    line_count = len(matching_lines)
    lines_str = f"{line_count} settlement line{'s' if line_count != 1 else ''}"

    if rec_status == 'matched':
        explanation = (
            f"Payment '{norm_target}' is fully reconciled. Expected net amount is {expected} paise{dup_str}, "
            f"and exactly {settled} paise was settled across {lines_str}. Outstanding difference is 0 paise."
        )
    elif rec_status == 'short':
        explanation = (
            f"Payment '{norm_target}' is under-settled. Expected net amount is {expected} paise{dup_str}, "
            f"but only {settled} paise was settled across {lines_str}. Deficit of {difference} paise remains to be settled."
        )
    elif rec_status == 'excess':
        explanation = (
            f"Payment '{norm_target}' has excess settlement. Expected net amount is {expected} paise{dup_str}, "
            f"but {settled} paise was settled across {lines_str}. Surplus of {-difference} paise detected."
        )
    elif rec_status == 'missing':
        explanation = (
            f"Payment '{norm_target}' is missing settlement. Expected net amount is {expected} paise{dup_str}, "
            f"but 0 matching settlement lines were found. Entire expected amount ({expected} paise) remains unsettled."
        )
    else:
        explanation = f"Payment '{norm_target}' status: {rec_status}."

    return {
        'target_ref': norm_target,
        'available_refs': available_refs,
        'status': rec_status,
        'found': True,
        'summary': {
            'captured': captured_paise,
            'refunds': refunds_paise,
            'expected': expected,
            'settled': settled,
            'difference': difference
        },
        'sequence': sequence,
        'explanation': explanation
    }

def render_investigation_studio(data, target_ref=None):
    from html import escape
    res = investigate(data, target_ref)
    if not res['found']:
        options = ''.join(f'<option value="{escape(r)}">{escape(r)}</option>' for r in res.get('available_refs', []))
        selector_html = f'''
        <div class="studio-selector">
            <label for="investigate_ref"><strong>Select Reference:</strong></label>
            <select id="investigate_ref" name="investigate_ref" form="ledger-form" onchange="document.getElementById('ledger-form').submit()">
                {options}
            </select>
            <noscript><button type="submit" form="ledger-form">Inspect</button></noscript>
        </div>
        ''' if options else ''
        return f'''
        <section class="studio-section">
            <div class="studio-header">
                <h2>Visual Investigation Studio</h2>
                {selector_html}
            </div>
            <p class="studio-notice">{escape(res["explanation"])}</p>
        </section>
        '''

    options = ''.join(
        f'<option value="{escape(r)}"{ " selected" if r == res["target_ref"] else "" }>Payment {escape(r)}</option>'
        for r in res['available_refs']
    )
    s = res['summary']
    status_cls = f"badge-{res['status']}"

    seq_html = []
    for item in res['sequence']:
        itype = item['type']
        badge_cls = f"badge-{itype}"
        seq_html.append(
            f'<li><span class="badge {badge_cls}">{escape(itype.replace("_", " ").upper())}</span> '
            f'<span>{escape(item["description"])}</span></li>'
        )

    return f'''
    <section class="studio-section">
        <div class="studio-header">
            <div>
                <h2>Visual Investigation Studio</h2>
                <small>Deep-dive forensic reconciliation per payment reference</small>
            </div>
            <div class="studio-selector">
                <label for="investigate_ref"><strong>Investigate:</strong></label>
                <select id="investigate_ref" name="investigate_ref" form="ledger-form" onchange="document.getElementById('ledger-form').submit()">
                    {options}
                </select>
                <noscript><button type="submit" form="ledger-form">Inspect</button></noscript>
            </div>
        </div>

        <div class="summary-grid">
            <div class="summary-card">
                <span class="summary-label">Captured</span>
                <span class="summary-val">{s["captured"]} <small>paise</small></span>
            </div>
            <div class="summary-card">
                <span class="summary-label">Refunds</span>
                <span class="summary-val">{s["refunds"]} <small>paise</small></span>
            </div>
            <div class="summary-card highlight">
                <span class="summary-label">Expected Net</span>
                <span class="summary-val">{s["expected"]} <small>paise</small></span>
            </div>
            <div class="summary-card">
                <span class="summary-label">Settled</span>
                <span class="summary-val">{s["settled"]} <small>paise</small></span>
            </div>
            <div class="summary-card status-card {status_cls}">
                <span class="summary-label">Difference ({escape(res["status"].upper())})</span>
                <span class="summary-val">{s["difference"]} <small>paise</small></span>
            </div>
        </div>

        <div class="explanation-box">
            <strong>Deterministic Analysis:</strong> {escape(res["explanation"])}
        </div>

        <div class="sequence-box">
            <h3>Chronological Event Sequence</h3>
            <ol class="event-sequence">
                {''.join(seq_html)}
            </ol>
        </div>
    </section>
    '''
