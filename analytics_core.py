"""Pure deterministic analytics, KPI math, insights, and priority ranking."""

from __future__ import annotations

from typing import Any

from exceptions_core import ALL_CATEGORIES, compute_overview, enrich_with_investigations
from money import format_paise, safe_ratio

HIGH_MATCH_RATE_THRESHOLD = 90.0
CATEGORY_LABELS = {
    "matched": "Matched",
    "missing": "Missing",
    "short": "Short",
    "excess": "Excess",
}
_CATEGORY_PRIORITY = {"missing": 3, "short": 2, "excess": 1}


def _priority_label(item: dict[str, Any]) -> str:
    if item["category"] == "missing" and item["status"] == "open":
        return "P1 · Critical"
    if item["category"] == "missing" or (item["category"] == "short" and item["status"] == "open"):
        return "P2 · High"
    return "P3 · Standard"


def build_insights(
    records: list[dict[str, Any]],
    overview: dict[str, int],
    *,
    total_shortfall: int,
    total_excess: int,
    unsettled_missing_expected: int,
    success_rate: float,
) -> list[dict[str, Any]]:
    """Generate up to 5 deterministic, data-backed insights ranked by priority."""
    total = overview["total_records"]
    if total == 0:
        return [
            {
                "id": "empty_dataset",
                "severity": "info",
                "priority": 100,
                "title": "No reconciliation records loaded",
                "message": "Load payment match records to compute exception breakdowns and insights.",
            }
        ]

    candidates: list[dict[str, Any]] = []
    exceptions_total = overview["total_exceptions"]

    if exceptions_total == 0:
        candidates.append(
            {
                "id": "no_exceptions",
                "severity": "success",
                "priority": 95,
                "title": "Zero settlement exceptions",
                "message": f"All {total} reconciled references matched with zero exceptions.",
            }
        )
        return candidates

    if overview["unresolved"] == 0 and overview["resolved"] == exceptions_total:
        candidates.append(
            {
                "id": "all_resolved",
                "severity": "success",
                "priority": 90,
                "title": "All exceptions resolved",
                "message": (
                    f"All {exceptions_total} exceptions are marked resolved "
                    f"(0 open, 0 investigating)."
                ),
            }
        )

    if overview["unresolved"] > 0:
        candidates.append(
            {
                "id": "unresolved_backlog",
                "severity": "warning",
                "priority": 85,
                "title": "Unresolved exception queue",
                "message": (
                    f"{overview['unresolved']} of {exceptions_total} exceptions remain unresolved "
                    f"({overview['open']} open, {overview['investigating']} investigating)."
                ),
            }
        )

    cat_counts = {cat: overview[cat] for cat in ("missing", "short", "excess") if overview[cat] > 0}
    if cat_counts:
        top_cat, top_count = max(cat_counts.items(), key=lambda kv: (kv[1], _CATEGORY_PRIORITY[kv[0]]))
        pct = safe_ratio(top_count, exceptions_total, as_percent=True, decimals=1)
        candidates.append(
            {
                "id": "dominant_category",
                "severity": "info",
                "priority": 80,
                "title": f"{CATEGORY_LABELS[top_cat]} is the largest exception group",
                "message": (
                    f"{CATEGORY_LABELS[top_cat]} accounts for {top_count} of {exceptions_total} "
                    f"exceptions ({pct:.1f}%)."
                ),
            }
        )

    cat_values = {
        "missing": unsettled_missing_expected,
        "short": total_shortfall,
        "excess": total_excess,
    }
    total_discrepancy = sum(cat_values.values())
    if total_discrepancy > 0:
        top_val_cat, top_val = max(cat_values.items(), key=lambda kv: (kv[1], _CATEGORY_PRIORITY[kv[0]]))
        val_pct = safe_ratio(top_val, total_discrepancy, as_percent=True, decimals=1)
        candidates.append(
            {
                "id": "largest_discrepancy_category",
                "severity": "info",
                "priority": 75,
                "title": f"{CATEGORY_LABELS[top_val_cat]} drives the highest value variance",
                "message": (
                    f"{CATEGORY_LABELS[top_val_cat]} contributes {format_paise(top_val)} "
                    f"({val_pct:.1f}% of {format_paise(total_discrepancy)} total discrepancy value)."
                ),
            }
        )

    short_records = [r for r in records if r["category"] == "short"]
    if short_records:
        biggest_short = max(short_records, key=lambda r: (r["difference"], -ord(r["ref"][0]) if r["ref"] else 0))
        # Deterministic tie-break by smallest ref ascending
        biggest_short = min(
            [r for r in short_records if r["difference"] == biggest_short["difference"]],
            key=lambda r: r["ref"],
        )
        candidates.append(
            {
                "id": "largest_shortfall",
                "severity": "warning",
                "priority": 70,
                "title": f"Largest shortfall: {biggest_short['display_ref']}",
                "message": (
                    f"{biggest_short['display_ref']} is short by {format_paise(biggest_short['difference'])} "
                    f"(expected {format_paise(biggest_short['expected'])}, "
                    f"settled {format_paise(biggest_short['settled'])})."
                ),
                "ref": biggest_short["ref"],
            }
        )

    excess_records = [r for r in records if r["category"] == "excess"]
    if excess_records:
        max_excess_diff = max(r["difference"] for r in excess_records)
        biggest_excess = min(
            [r for r in excess_records if r["difference"] == max_excess_diff],
            key=lambda r: r["ref"],
        )
        candidates.append(
            {
                "id": "largest_excess",
                "severity": "info",
                "priority": 65,
                "title": f"Largest excess: {biggest_excess['display_ref']}",
                "message": (
                    f"{biggest_excess['display_ref']} settled {format_paise(biggest_excess['difference'])} "
                    f"above expected ({format_paise(biggest_excess['settled'])} vs "
                    f"{format_paise(biggest_excess['expected'])})."
                ),
                "ref": biggest_excess["ref"],
            }
        )

    if success_rate >= HIGH_MATCH_RATE_THRESHOLD:
        candidates.append(
            {
                "id": "high_match_rate",
                "severity": "success",
                "priority": 60,
                "title": "High reconciliation match rate",
                "message": (
                    f"Match rate is {success_rate:.1f}%, meeting the "
                    f"{HIGH_MATCH_RATE_THRESHOLD:.1f}% threshold."
                ),
            }
        )

    candidates.sort(key=lambda c: c["priority"], reverse=True)
    return candidates[:5]


def build_analytics(
    records: list[dict[str, Any]],
    investigations_by_ref: dict[str, dict[str, Any]],
    recent_activity: list[dict[str, Any]],
    *,
    warning: str | None = None,
) -> dict[str, Any]:
    """Compute all Insights Dashboard sections from classified records and store state."""
    overview = compute_overview(records, investigations_by_ref)
    total = overview["total_records"]
    matched = overview["matched"]
    total_exceptions = overview["total_exceptions"]

    success_rate = safe_ratio(matched, total, as_percent=True, decimals=1)
    exception_rate = safe_ratio(total_exceptions, total, as_percent=True, decimals=1)

    total_expected = sum(r["expected"] for r in records)
    with_rows = [r for r in records if r["settled"] is not None]
    total_settled = sum(r["settled"] for r in with_rows)

    missing_records = [r for r in records if r["category"] == "missing"]
    short_records = [r for r in records if r["category"] == "short"]
    excess_records = [r for r in records if r["category"] == "excess"]
    matched_records = [r for r in records if r["category"] == "matched"]

    unsettled_missing_expected = sum(r["expected"] for r in missing_records)
    total_shortfall = sum(r["difference"] for r in short_records)
    total_excess = sum(r["difference"] for r in excess_records)
    net_variance = total_settled - sum(r["expected"] for r in with_rows)

    settled_on_matched = sum(r["settled"] for r in matched_records)
    settled_on_short = sum(r["settled"] for r in short_records)
    expected_on_excess = sum(r["expected"] for r in excess_records)
    expected_on_missing = unsettled_missing_expected

    reconciliation_identity = {
        "total_expected": total_expected,
        "settled_on_matched": settled_on_matched,
        "settled_on_short": settled_on_short,
        "shortfall_on_short": total_shortfall,
        "expected_on_excess": expected_on_excess,
        "expected_on_missing": expected_on_missing,
        "rhs_sum": (
            settled_on_matched
            + settled_on_short
            + total_shortfall
            + expected_on_excess
            + expected_on_missing
        ),
    }

    discrepancy_by_cat = {
        "matched": 0,
        "missing": unsettled_missing_expected,
        "short": total_shortfall,
        "excess": total_excess,
    }
    breakdown = [
        {
            "category": cat,
            "label": CATEGORY_LABELS[cat],
            "count": overview[cat],
            "percent": safe_ratio(overview[cat], total, as_percent=True, decimals=1),
            "discrepancy": discrepancy_by_cat[cat],
            "discrepancy_formatted": format_paise(discrepancy_by_cat[cat]),
        }
        for cat in ALL_CATEGORIES
    ]

    enriched = enrich_with_investigations(records, investigations_by_ref)
    unresolved_items = [
        r for r in enriched if r["category"] != "matched" and r["status"] in ("open", "investigating")
    ]
    unresolved_items.sort(
        key=lambda r: (
            -_CATEGORY_PRIORITY[r["category"]],
            -r["difference"],
            0 if r["status"] == "open" else 1,
            r["ref"],
        )
    )
    needs_attention = [
        {
            "ref": item["ref"],
            "display_ref": item["display_ref"],
            "category": item["category"],
            "status": item["status"],
            "difference": item["difference"],
            "difference_formatted": item["difference_formatted"],
            "expected_formatted": item["expected_formatted"],
            "settled_formatted": item["settled_formatted"],
            "priority": _priority_label(item),
            "last_updated": item["last_updated"],
        }
        for item in unresolved_items[:10]
    ]

    insights = build_insights(
        records,
        overview,
        total_shortfall=total_shortfall,
        total_excess=total_excess,
        unsettled_missing_expected=unsettled_missing_expected,
        success_rate=success_rate,
    )

    return {
        "warning": warning,
        "overview": overview,
        "kpis": {
            "total_records": total,
            "matched": matched,
            "total_exceptions": total_exceptions,
            "success_rate": success_rate,
            "exception_rate": exception_rate,
            "unresolved": overview["unresolved"],
            "resolved": overview["resolved"],
            "total_expected": total_expected,
            "total_expected_formatted": format_paise(total_expected),
            "total_settled": total_settled,
            "total_settled_formatted": format_paise(total_settled),
            "unsettled_missing_expected": unsettled_missing_expected,
            "unsettled_missing_expected_formatted": format_paise(unsettled_missing_expected),
            "total_shortfall": total_shortfall,
            "total_shortfall_formatted": format_paise(total_shortfall),
            "total_excess": total_excess,
            "total_excess_formatted": format_paise(total_excess),
            "net_variance": net_variance,
            "net_variance_formatted": format_paise(net_variance),
        },
        "breakdown": breakdown,
        "expected_vs_settled": {
            "expected": total_expected,
            "expected_formatted": format_paise(total_expected),
            "settled": total_settled,
            "settled_formatted": format_paise(total_settled),
            "shortfall": total_shortfall,
            "shortfall_formatted": format_paise(total_shortfall),
            "excess": total_excess,
            "excess_formatted": format_paise(total_excess),
            "unsettled_missing_expected": unsettled_missing_expected,
            "unsettled_missing_expected_formatted": format_paise(unsettled_missing_expected),
            "net_variance": net_variance,
            "net_variance_formatted": format_paise(net_variance),
        },
        "performance": {
            "processed": total,
            "matched": matched,
            "unresolved": overview["unresolved"],
            "resolved": overview["resolved"],
            "success_rate": success_rate,
            "exception_rate": exception_rate,
        },
        "reconciliation_identity": reconciliation_identity,
        "insights": insights,
        "needs_attention": needs_attention,
        "recent_activity": recent_activity,
    }
