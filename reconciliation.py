"""Reconciliation, analytics, and exception-investigation calculations for LedgerMatch.

All monetary values are computed in exact integer paise using the core workflows
in workflows.py (`net`, `state`, `normalize_ref`, `match`) to avoid floating-point
drift and guarantee consistency across the workbench, exception center, and
analytics dashboard.
"""

from __future__ import annotations

import csv
from io import StringIO
from typing import Any

from inputs import parse, whole
from workflows import match, net, normalize_ref, state

VALID_STATUSES = ("open", "investigating", "resolved")
EXCEPTION_CATEGORIES = ("missing", "short", "excess")
ALL_CATEGORIES = ("matched", "missing", "short", "excess")

CATEGORY_LABELS = {
    "matched": "Matched",
    "missing": "Missing",
    "short": "Short Settlement",
    "excess": "Excess Settlement",
}

STATUS_LABELS = {
    "open": "Open",
    "investigating": "Investigating",
    "resolved": "Resolved",
}

PRESETS: dict[str, dict[str, Any]] = {
    "fintech_batch": {
        "id": "fintech_batch",
        "name": "Fintech Merchant Batch (Default)",
        "description": (
            "Realistic merchant settlement cycle with duplicate webhooks, "
            "reference formatting variations, split payouts, missing settlements, "
            "shortfalls, and excess postings."
        ),
        "events": "\n".join([
            "ORD-2026-101,EVT-101-A,12500000",
            "ORD-2026-101,EVT-101-A,12500000",
            "ORD-2026-102,EVT-102-A,4850000",
            "ORD-2026-102,EVT-102-R,-350000",
            "ORD-2026-103,EVT-103-A,3200000",
            "ORD-2026-104,EVT-104-A,1950000",
            "ORD-2026-105,EVT-105-A,6400000",
            "ORD-2026-105,EVT-105-A,6400000",
            "ORD-2026-106,EVT-106-A,2750000",
            "ORD-2026-107,EVT-107-A,1420000",
            "ORD-2026-108,EVT-108-A,890000",
            "ORD-2026-109,EVT-109-A,5100000",
            "ORD-2026-110,EVT-110-A,2250000",
        ]),
        "settled": "\n".join([
            "STL-9001,ord2026101,7500000",
            "STL-9002, ORD-2026-101 ,5000000",
            "STL-9003,ORD2026102,4500000",
            "STL-9004,ord-2026-103,2950000",
            "STL-9005,ORD-2026-105,6650000",
            "STL-9006,ORD2026106,2750000",
            "STL-9007,ord-2026-107,1180000",
            "STL-9008,ORD-2026-108,890000",
            "STL-9009,ord2026110,2400000",
        ]),
        "refunds": "\n".join([
            "ORD-2026-101,12500000,0",
            "ORD-2026-102,4850000,350000",
            "ORD-2026-103,3200000,0",
            "ORD-2026-106,2750000,2750000",
            "ORD-2026-107,1420000,1600000",
        ]),
    },
    "campus_starter": {
        "id": "campus_starter",
        "name": "Campus Shop Starter (Original)",
        "description": (
            "Original two-payment starter dataset from product.py demonstrating "
            "duplicate capture deduplication and a short settlement."
        ),
        "events": "A,A-01,1000\nA,A-01,1000\nB,B-01,1000",
        "settled": "S-01,A,500\nS-02,A,500\nS-03,B,900",
        "refunds": "A,1000,0\nB,1000,200",
    },
    "high_exception": {
        "id": "high_exception",
        "name": "High-Discrepancy Audit Cycle",
        "description": (
            "Audit stress batch with multiple missing payouts, fee shortfalls, "
            "and over-settlements across normalized reference formats."
        ),
        "events": "\n".join([
            "PAY-8801,E-8801,10000000",
            "PAY-8802,E-8802,7500000",
            "PAY-8803,E-8803,4200000",
            "PAY-8804,E-8804,3100000",
            "PAY-8805,E-8805,1800000",
            "PAY-8806,E-8806,5600000",
        ]),
        "settled": "\n".join([
            "STL-101,pay8801,9450000",
            "STL-102,PAY-8803,4650000",
            "STL-103,PAY8804,3100000",
            "STL-104,pay-8806,5200000",
        ]),
        "refunds": "\n".join([
            "PAY-8801,10000000,0",
            "PAY-8802,7500000,0",
            "PAY-8804,3100000,500000",
        ]),
    },
}

DEFAULT_PRESET_ID = "fintech_batch"


def format_inr(paise: int) -> str:
    """Format an integer paise amount as Indian Rupee currency (e.g. ₹1,00,000.00)."""
    sign = "-" if paise < 0 else ""
    abs_paise = abs(int(paise))
    rupees, rem = divmod(abs_paise, 100)
    rupee_str = _group_indian_digits(rupees)
    return f"{sign}₹{rupee_str}.{rem:02d}"


def _group_indian_digits(value: int) -> str:
    """Format a non-negative integer using Indian numbering groups (xx,xx,xxx)."""
    s = str(value)
    if len(s) <= 3:
        return s
    last_three = s[-3:]
    rest = s[:-3]
    groups = []
    while len(rest) > 2:
        groups.append(rest[-2:])
        rest = rest[:-2]
    if rest:
        groups.append(rest)
    groups.reverse()
    return ",".join(groups) + "," + last_three


def parse_csv_inputs(raw_values: dict[str, str]) -> dict[str, list[list[str]]]:
    """Parse raw CSV textarea strings into validated row lists."""
    parsed: dict[str, list[list[str]]] = {}
    field_specs = [
        ("events", "Payment notifications", True),
        ("settled", "Settlement lines", False),
        ("refunds", "Refund review", False),
    ]
    for key, label, required_nonempty in field_specs:
        raw_text = raw_values.get(key, "").strip()
        if not raw_text:
            if required_nonempty:
                raise ValueError(f"{label}: enter 1 to 200 complete rows.")
            parsed[key] = []
            continue
        rows = list(csv.reader(StringIO(raw_text), strict=True))
        if len(rows) > 200 or any(not row or any(not v.strip() for v in row) for row in rows):
            raise ValueError(f"{label}: enter 1 to 200 complete rows.")
        parsed[key] = rows
    return parsed


def reconcile_datasets(datasets: dict[str, list[list[str]]]) -> dict[str, Any]:
    """Run reconciliation over parsed CSV datasets using workflows.py primitives."""
    events = parse(datasets.get("events", []), [str, str, int], "Payment notifications")
    lines = parse(datasets.get("settled", []), [str, str, int], "Settlement lines")
    refunds = parse(datasets.get("refunds", []), [str, whole, int], "Refund review")

    if len({line_id for line_id, _, _ in lines}) != len(lines):
        raise ValueError("Settlement line IDs must be unique")
    if any(cap == 0 for _, cap, _ in refunds):
        raise ValueError("Refund review: capture must be positive")

    settlement_rows = [(ref, amount) for _, ref, amount in lines]

    ordered_refs = list(
        dict.fromkeys(
            [normalize_ref(r) for r, _, _ in events]
            + [normalize_ref(r) for _, r, _ in lines]
        )
    )

    refund_by_ref: dict[str, dict[str, Any]] = {}
    refund_reviews: list[dict[str, Any]] = []
    for raw_ref, capture, cumulative_refund in refunds:
        norm_ref = normalize_ref(raw_ref)
        refund_state = state(capture, cumulative_refund)
        entry = {
            "ref": norm_ref,
            "raw_ref": raw_ref,
            "capture": capture,
            "capture_formatted": format_inr(capture),
            "refund": cumulative_refund,
            "refund_formatted": format_inr(cumulative_refund),
            "state": refund_state,
        }
        refund_reviews.append(entry)
        refund_by_ref[norm_ref] = entry

    payments: list[dict[str, Any]] = []
    for norm_ref in ordered_refs:
        matching_events = [
            (raw_ref, event_id, amount)
            for raw_ref, event_id, amount in events
            if normalize_ref(raw_ref) == norm_ref
        ]
        seen_ids: set[str] = set()
        event_details = []
        duplicates_removed = 0
        for raw_ref, event_id, amount in matching_events:
            is_dup = event_id in seen_ids
            if is_dup:
                duplicates_removed += 1
            else:
                seen_ids.add(event_id)
            event_details.append({
                "event_id": event_id,
                "raw_ref": raw_ref,
                "amount": amount,
                "amount_formatted": format_inr(amount),
                "duplicate": is_dup,
            })

        expected = net([(event_id, amount) for _, event_id, amount in matching_events])

        settled_lines = [
            {
                "line_id": line_id,
                "raw_ref": raw_ref,
                "amount": amount,
                "amount_formatted": format_inr(amount),
            }
            for line_id, raw_ref, amount in lines
            if normalize_ref(raw_ref) == norm_ref
        ]
        settled = sum(item["amount"] for item in settled_lines)
        category = match(norm_ref, expected, settlement_rows)

        if category == "matched":
            discrepancy = 0
        elif category == "missing":
            discrepancy = abs(expected)
        elif category == "short":
            discrepancy = max(0, expected - settled)
        else:
            discrepancy = max(0, settled - expected)

        signed_variance = settled - expected
        raw_refs = list(
            dict.fromkeys(
                [raw_ref for raw_ref, _, _ in matching_events]
                + [item["raw_ref"] for item in settled_lines]
            )
        )

        payments.append({
            "ref": norm_ref,
            "raw_refs": raw_refs,
            "expected": expected,
            "expected_formatted": format_inr(expected),
            "settled": settled,
            "settled_formatted": format_inr(settled),
            "discrepancy": discrepancy,
            "discrepancy_formatted": format_inr(discrepancy),
            "signed_variance": signed_variance,
            "signed_variance_formatted": format_inr(signed_variance),
            "category": category,
            "category_label": CATEGORY_LABELS[category],
            "is_exception": category != "matched",
            "event_count": len(event_details),
            "unique_event_count": len(seen_ids),
            "duplicates_removed": duplicates_removed,
            "events": event_details,
            "settlement_lines": settled_lines,
            "refund_info": refund_by_ref.get(norm_ref),
        })

    return {
        "payments": payments,
        "exceptions": [p for p in payments if p["is_exception"]],
        "refund_reviews": refund_reviews,
    }


def merge_investigations(
    exceptions: list[dict[str, Any]],
    investigations_map: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Attach persisted investigation status, notes, and history to exception records."""
    merged = []
    for item in exceptions:
        ref = item["ref"]
        inv = investigations_map.get(ref)
        enriched = dict(item)
        if inv:
            status = inv.get("status", "open")
            if status not in VALID_STATUSES:
                status = "open"
            enriched["status"] = status
            enriched["status_label"] = STATUS_LABELS[status]
            enriched["created_at"] = inv.get("created_at")
            enriched["updated_at"] = inv.get("updated_at")
            enriched["notes"] = list(inv.get("notes", []))
            enriched["history"] = list(inv.get("history", []))
        else:
            enriched["status"] = "open"
            enriched["status_label"] = STATUS_LABELS["open"]
            enriched["created_at"] = None
            enriched["updated_at"] = None
            enriched["notes"] = []
            enriched["history"] = []
        enriched["note_count"] = len(enriched["notes"])
        merged.append(enriched)
    return merged


def filter_exceptions(
    exceptions: list[dict[str, Any]],
    query: str = "",
    exc_type: str = "all",
    status: str = "all",
    sort_by: str = "discrepancy_desc",
) -> list[dict[str, Any]]:
    """Search, filter, and sort exception records without mutating input data."""
    q = query.strip().lower()
    type_filter = exc_type.strip().lower() if exc_type else "all"
    status_filter = status.strip().lower() if status else "all"

    filtered = []
    for item in exceptions:
        if type_filter != "all" and item["category"] != type_filter:
            continue
        if status_filter != "all" and item.get("status", "open") != status_filter:
            continue
        if q:
            haystack = [item["ref"].lower()] + [r.lower() for r in item.get("raw_refs", [])]
            if not any(q in candidate for candidate in haystack):
                continue
        filtered.append(item)

    if sort_by == "discrepancy_asc":
        filtered.sort(key=lambda x: (x["discrepancy"], x["ref"]))
    elif sort_by == "updated_desc":
        filtered.sort(
            key=lambda x: (x.get("updated_at") or "", x["discrepancy"]),
            reverse=True,
        )
    elif sort_by == "updated_asc":
        filtered.sort(
            key=lambda x: (x.get("updated_at") is None, x.get("updated_at") or "", x["ref"])
        )
    elif sort_by == "ref_asc":
        filtered.sort(key=lambda x: x["ref"])
    else:  # discrepancy_desc default
        filtered.sort(key=lambda x: (-x["discrepancy"], x["ref"]))

    return filtered


def compute_analytics(
    payments: list[dict[str, Any]],
    investigations_map: dict[str, dict[str, Any]] | None = None,
    refund_reviews: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Compute KPIs, breakdowns, comparisons, insights, and attention records."""
    inv_map = investigations_map or {}
    total_transactions = len(payments)

    matched = [p for p in payments if p["category"] == "matched"]
    missing = [p for p in payments if p["category"] == "missing"]
    short = [p for p in payments if p["category"] == "short"]
    excess = [p for p in payments if p["category"] == "excess"]
    exceptions = merge_investigations(
        [p for p in payments if p["is_exception"]],
        inv_map,
    )

    matched_count = len(matched)
    exception_count = len(exceptions)
    missing_count = len(missing)
    short_count = len(short)
    excess_count = len(excess)

    open_count = sum(1 for e in exceptions if e["status"] == "open")
    investigating_count = sum(1 for e in exceptions if e["status"] == "investigating")
    resolved_count = sum(1 for e in exceptions if e["status"] == "resolved")
    unresolved_count = open_count + investigating_count

    success_rate = round((matched_count / total_transactions) * 100, 1) if total_transactions else 0.0
    exception_rate = round((exception_count / total_transactions) * 100, 1) if total_transactions else 0.0

    total_expected = sum(p["expected"] for p in payments)
    total_settled = sum(p["settled"] for p in payments)
    total_missing_amount = sum(max(0, p["expected"]) for p in missing)
    total_shortfall = sum(max(0, p["expected"] - p["settled"]) for p in short)
    total_excess = sum(max(0, p["settled"] - p["expected"]) for p in excess)
    net_variance = total_settled - total_expected
    total_discrepancy_exposure = total_missing_amount + total_shortfall + total_excess
    duplicates_filtered = sum(p["duplicates_removed"] for p in payments)

    def pct(count: int) -> float:
        return round((count / total_transactions) * 100, 1) if total_transactions else 0.0

    breakdown = [
        {
            "key": "matched",
            "label": "Matched",
            "count": matched_count,
            "percentage": pct(matched_count),
            "amount": sum(p["expected"] for p in matched),
            "amount_formatted": format_inr(sum(p["expected"] for p in matched)),
        },
        {
            "key": "missing",
            "label": "Missing",
            "count": missing_count,
            "percentage": pct(missing_count),
            "amount": total_missing_amount,
            "amount_formatted": format_inr(total_missing_amount),
        },
        {
            "key": "short",
            "label": "Short",
            "count": short_count,
            "percentage": pct(short_count),
            "amount": total_shortfall,
            "amount_formatted": format_inr(total_shortfall),
        },
        {
            "key": "excess",
            "label": "Excess",
            "count": excess_count,
            "percentage": pct(excess_count),
            "amount": total_excess,
            "amount_formatted": format_inr(total_excess),
        },
    ]

    insights = _generate_insights(
        total_transactions=total_transactions,
        matched_count=matched_count,
        success_rate=success_rate,
        exceptions=exceptions,
        missing_count=missing_count,
        short_count=short_count,
        excess_count=excess_count,
        total_missing_amount=total_missing_amount,
        total_shortfall=total_shortfall,
        total_excess=total_excess,
        unresolved_count=unresolved_count,
        resolved_count=resolved_count,
        duplicates_filtered=duplicates_filtered,
        refund_reviews=refund_reviews or [],
    )

    attention_items = _build_attention_items(exceptions)

    return {
        "kpis": {
            "total_transactions": total_transactions,
            "matched_transactions": matched_count,
            "exception_transactions": exception_count,
            "success_rate": success_rate,
            "exception_rate": exception_rate,
            "total_expected": total_expected,
            "total_expected_formatted": format_inr(total_expected),
            "total_settled": total_settled,
            "total_settled_formatted": format_inr(total_settled),
            "total_shortfall": total_shortfall,
            "total_shortfall_formatted": format_inr(total_shortfall),
            "total_excess": total_excess,
            "total_excess_formatted": format_inr(total_excess),
            "total_missing_amount": total_missing_amount,
            "total_missing_amount_formatted": format_inr(total_missing_amount),
            "net_variance": net_variance,
            "net_variance_formatted": format_inr(net_variance),
            "total_discrepancy_exposure": total_discrepancy_exposure,
            "total_discrepancy_exposure_formatted": format_inr(total_discrepancy_exposure),
            "duplicates_filtered": duplicates_filtered,
        },
        "overview": {
            "total_exceptions": exception_count,
            "open_exceptions": open_count,
            "investigating_exceptions": investigating_count,
            "resolved_exceptions": resolved_count,
            "unresolved_exceptions": unresolved_count,
            "missing_count": missing_count,
            "short_count": short_count,
            "excess_count": excess_count,
        },
        "breakdown": breakdown,
        "insights": insights,
        "attention_items": attention_items,
    }


def _generate_insights(
    *,
    total_transactions: int,
    matched_count: int,
    success_rate: float,
    exceptions: list[dict[str, Any]],
    missing_count: int,
    short_count: int,
    excess_count: int,
    total_missing_amount: int,
    total_shortfall: int,
    total_excess: int,
    unresolved_count: int,
    resolved_count: int,
    duplicates_filtered: int,
    refund_reviews: list[dict[str, Any]],
) -> list[dict[str, Any]]:
    """Produce deterministic, factual insights strictly supported by dataset values."""
    if total_transactions == 0:
        return [
            {
                "id": "empty_dataset",
                "tone": "neutral",
                "title": "No reconciliation records loaded",
                "message": "Submit payment notifications and settlement lines in the workbench to compute insights.",
            }
        ]

    insights: list[dict[str, Any]] = []
    exception_count = len(exceptions)

    if exception_count == 0:
        insights.append({
            "id": "all_matched",
            "tone": "positive",
            "title": "100% settlement agreement",
            "message": f"All {total_transactions} payment reference(s) settled with zero discrepancies.",
        })
    else:
        # 1. Dominant exception category by count
        counts = [
            ("short", "Short settlements", short_count),
            ("missing", "Missing settlements", missing_count),
            ("excess", "Excess settlements", excess_count),
        ]
        non_zero_counts = [c for c in counts if c[2] > 0]
        if non_zero_counts:
            top_cat, top_label, top_count = max(non_zero_counts, key=lambda x: x[2])
            tied = [c[1] for c in non_zero_counts if c[2] == top_count]
            share = round((top_count / exception_count) * 100, 1)
            if len(tied) == 1:
                insights.append({
                    "id": "top_category_count",
                    "tone": "warning",
                    "title": f"{top_label} lead exception volume",
                    "message": (
                        f"{top_label} represent {top_count} of {exception_count} "
                        f"exceptions ({share}%)."
                    ),
                    "filter_category": top_cat,
                })
            else:
                insights.append({
                    "id": "tied_category_count",
                    "tone": "warning",
                    "title": "Exception volume evenly distributed",
                    "message": (
                        f"{' and '.join(tied)} each account for {top_count} "
                        f"of {exception_count} exceptions ({share}% each)."
                    ),
                })

        # 2. Largest discrepancy contributor by monetary amount
        amounts = [
            ("missing", "Missing settlements", total_missing_amount),
            ("short", "Short settlements", total_shortfall),
            ("excess", "Excess settlements", total_excess),
        ]
        total_exposure = total_missing_amount + total_shortfall + total_excess
        non_zero_amounts = [a for a in amounts if a[2] > 0]
        if non_zero_amounts and total_exposure > 0:
            val_cat, val_label, val_amount = max(non_zero_amounts, key=lambda x: x[2])
            val_share = round((val_amount / total_exposure) * 100, 1)
            insights.append({
                "id": "top_discrepancy_value",
                "tone": "critical",
                "title": f"Highest value exposure in {val_label.lower()}",
                "message": (
                    f"{val_label} contribute {format_inr(val_amount)} ({val_share}% of "
                    f"{format_inr(total_exposure)} total discrepancy value)."
                ),
                "filter_category": val_cat,
            })

        # 3. Single largest discrepancy reference
        largest = max(exceptions, key=lambda e: e["discrepancy"])
        if largest["discrepancy"] > 0:
            insights.append({
                "id": "largest_single_exception",
                "tone": "critical",
                "title": f"Largest single discrepancy on {largest['ref']}",
                "message": (
                    f"{largest['ref']} ({largest['category_label']}) has a "
                    f"{format_inr(largest['discrepancy'])} variance "
                    f"(expected {largest['expected_formatted']}, settled {largest['settled_formatted']})."
                ),
                "ref": largest["ref"],
            })

        # 4. Investigation backlog / resolution progress
        if unresolved_count > 0:
            insights.append({
                "id": "unresolved_backlog",
                "tone": "warning",
                "title": f"{unresolved_count} unresolved exception(s) awaiting closure",
                "message": (
                    f"{unresolved_count} exception(s) remain Open or Investigating; "
                    f"{resolved_count} marked Resolved."
                ),
                "filter_status": "open",
            })
        else:
            insights.append({
                "id": "all_resolved",
                "tone": "positive",
                "title": "All exception investigations resolved",
                "message": (
                    f"All {resolved_count} identified exception(s) have been investigated "
                    "and marked Resolved (original classifications preserved)."
                ),
                "filter_status": "resolved",
            })

    # 5. Match rate / data hygiene observations (only when factually relevant)
    if total_transactions > 0 and success_rate >= 70.0 and exception_count > 0:
        insights.append({
            "id": "strong_match_rate",
            "tone": "positive",
            "title": "Majority of payments reconciled cleanly",
            "message": f"{matched_count} of {total_transactions} payments ({success_rate}%) matched exactly.",
        })

    if duplicates_filtered > 0:
        insights.append({
            "id": "duplicates_prevented",
            "tone": "neutral",
            "title": "Duplicate event postings prevented",
            "message": (
                f"{duplicates_filtered} duplicate payment notification event(s) were "
                "deduplicated by net() before reconciliation."
            ),
        })

    invalid_refunds = [r for r in refund_reviews if r["state"] == "invalid"]
    if invalid_refunds:
        refs = ", ".join(r["ref"] for r in invalid_refunds[:3])
        suffix = f" (+{len(invalid_refunds) - 3} more)" if len(invalid_refunds) > 3 else ""
        insights.append({
            "id": "invalid_refunds_detected",
            "tone": "warning",
            "title": f"{len(invalid_refunds)} invalid refund state(s) flagged",
            "message": f"Refund review detected negative or over-capture refund values on {refs}{suffix}.",
        })

    return insights


def _build_attention_items(exceptions: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Rank exceptions requiring attention strictly from observed status and discrepancy."""
    status_rank = {"open": 0, "investigating": 1, "resolved": 2}
    ordered = sorted(
        exceptions,
        key=lambda e: (status_rank.get(e["status"], 9), -e["discrepancy"], e["ref"]),
    )
    items = []
    for exc in ordered[:6]:
        if exc["status"] == "resolved":
            priority = "Resolved"
            reason = f"Closed · {exc['category_label']}"
        elif exc["category"] == "missing":
            priority = "High"
            reason = f"Missing settlement · {exc['discrepancy_formatted']} unsettled"
        elif exc["status"] == "open":
            priority = "High" if exc["discrepancy"] >= 100000 else "Medium"
            reason = f"Open · {exc['category_label']} ({exc['discrepancy_formatted']})"
        else:
            priority = "Medium"
            reason = f"Investigating · {exc['category_label']} ({exc['discrepancy_formatted']})"

        items.append({
            "ref": exc["ref"],
            "category": exc["category"],
            "category_label": exc["category_label"],
            "status": exc["status"],
            "status_label": exc["status_label"],
            "discrepancy": exc["discrepancy"],
            "discrepancy_formatted": exc["discrepancy_formatted"],
            "updated_at": exc.get("updated_at"),
            "priority": priority,
            "reason": reason,
        })
    return items
