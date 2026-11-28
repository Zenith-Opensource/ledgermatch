def net(events):
    seen_ids = set()
    total = 0
    i = 0

    while i < len(events):
        event_id = events[i][0]
        amount = events[i][1]

        if event_id not in seen_ids:
            seen_ids.add(event_id)
            total = total + amount

        i = i + 1

    return total


def state(capture, refund):
    if capture <= 0 or refund < 0 or refund > capture:
        return "invalid"
    elif refund == 0:
        return "captured"
    elif refund == capture:
        return "refunded"
    else:
        return "partial"


def match(ref, expected, rows):
    clean_ref = ref.replace("-", "").strip().lower()

    total = 0
    found = False
    i = 0

    while i < len(rows):
        row_ref = rows[i][0]
        amount = rows[i][1]
        clean_row_ref = row_ref.replace("-", "").strip().lower()

        if clean_ref == clean_row_ref:
            found = True
            total = total + amount

        i = i + 1

    if found == False:
        return "missing"
    elif total == expected:
        return "matched"
    elif total < expected:
        return "short"
    else:
        return "excess"

