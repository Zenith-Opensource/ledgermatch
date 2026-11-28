"""Pure reconciliation classification and filtering built on workflows.py."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from money import format_paise, format_settled
from workflows import match, normalize_ref

EXCEPTION_CATEGORIES = ("missing", "short", "excess")
ALL_CATEGORIES = ("matched", "missing", "short", "excess")
VALID_STATUSES = ("open", "investigating", "resolved")


def sum_matching_rows(ref: str, rows: list[tuple[str, int]] | list[list[Any]]) -> tuple[int | None, int]:
    """Sum settlement row amounts matching normalized ref without deduplicating amounts.

    Returns (settled_sum, row_count). Returns (None, 0) when no row matches.
    """
    target = normalize_ref(ref)
    amounts = [int(amount) for row_ref, amount in rows if normalize_ref(row_ref) == target]
    if not amounts:
        return None, 0
    return sum(amounts), len(amounts)


def classify_record(ref: str, expected: int, rows: list[tuple[str, int]] | list[list[Any]]) -> dict[str, Any]:
    """Classify one reference by calling workflows.match and workflows.normalize_ref.

    Odd-input rules:
    - Zero expected with a zero-amount row -> matched (difference 0).
    - Zero expected with no row -> missing (settled None, difference 0).
    - Negative expected/settled -> category comes from workflows.match; difference
      is always a non-negative magnitude (abs(expected) for missing,
      expected - settled for short, settled - expected for excess, 0 for matched).
    """
    if isinstance(expected, bool) or not isinstance(expected, int):
        raise TypeError(f"expected must be an int, got {type(expected).__name__}")

    norm_ref = normalize_ref(ref)
    display_ref = str(ref).strip() or norm_ref
    category = match(norm_ref, expected, rows)
    settled, row_count = sum_matching_rows(norm_ref, rows)

    if category == "matched":
        difference = 0
    elif category == "missing":
        difference = abs(expected)
    elif category == "short":
        assert settled is not None
        difference = expected - settled
    else:  # excess
        assert settled is not None
        difference = settled - expected

    return {
        "ref": norm_ref,
        "display_ref": display_ref,
        "expected": expected,
        "settled": settled,
        "difference": difference,
        "category": category,
        "row_count": row_count,
        "expected_formatted": format_paise(expected),
        "settled_formatted": format_settled(settled),
        "difference_formatted": format_paise(difference),
    }


def reconcile_records(raw_records: list[tuple[str, int, list[Any]]]) -> list[dict[str, Any]]:
    """Aggregate and classify raw (ref, expected, rows) records by normalized ref.

    If multiple entries share a normalized reference, their expected amounts are
    summed and their settlement rows concatenated (preserving every row without
    deduplicating amounts), keeping the first seen display_ref.
    """
    grouped: dict[str, dict[str, Any]] = {}
    for ref, expected, rows in raw_records:
        if isinstance(expected, bool) or not isinstance(expected, int):
            raise TypeError(f"expected must be an int, got {type(expected).__name__}")
        norm = normalize_ref(ref)
        if norm not in grouped:
            grouped[norm] = {
                "display_ref": str(ref).strip() or norm,
                "expected": expected,
                "rows": list(rows),
            }
        else:
            grouped[norm]["expected"] += expected
            grouped[norm]["rows"].extend(rows)

    return [
        classify_record(entry["display_ref"], entry["expected"], entry["rows"])
        for entry in grouped.values()
    ]


def load_match_records(jsonl_path: str | Path) -> list[dict[str, Any]]:
    """Load and classify all 'match' operations from a JSONL dataset."""
    path = Path(jsonl_path)
    raw: list[tuple[str, int, list[Any]]] = []
    with path.open(encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            row = json.loads(line)
            if row.get("operation") == "match":
                ref, expected, rows = row["inputs"]
                raw.append((ref, expected, rows))
    return reconcile_records(raw)


def compute_overview(
    records: list[dict[str, Any]],
    investigations_by_ref: dict[str, dict[str, Any]],
) -> dict[str, int]:
    """Compute single-source-of-truth counts for Exception Center and Insights.

    Matched records are excluded from exception and status counts even if a
    stale investigation record exists for that normalized reference.
    """
    counts = {
        "total_records": len(records),
        "matched": 0,
        "total_exceptions": 0,
        "missing": 0,
        "short": 0,
        "excess": 0,
        "open": 0,
        "investigating": 0,
        "resolved": 0,
        "unresolved": 0,
        "reclassified_matched": 0,
    }
    for rec in records:
        cat = rec["category"]
        if cat == "matched":
            counts["matched"] += 1
            if rec["ref"] in investigations_by_ref:
                counts["reclassified_matched"] += 1
            continue

        counts["total_exceptions"] += 1
        counts[cat] += 1
        inv = investigations_by_ref.get(rec["ref"])
        status = inv["status"] if inv else "open"
        if status not in VALID_STATUSES:
            status = "open"
        counts[status] += 1

    counts["unresolved"] = counts["open"] + counts["investigating"]
    return counts


def enrich_with_investigations(
    records: list[dict[str, Any]],
    investigations_by_ref: dict[str, dict[str, Any]],
) -> list[dict[str, Any]]:
    """Attach investigation status and last_updated metadata to classified records."""
    enriched: list[dict[str, Any]] = []
    for rec in records:
        inv = investigations_by_ref.get(rec["ref"])
        is_matched = rec["category"] == "matched"
        item = dict(rec)
        if inv:
            item["status"] = inv["status"]
            item["last_updated"] = inv["updated_at"]
            item["note_count"] = inv.get("note_count", 0)
            item["has_history"] = True
            item["is_reclassified"] = is_matched
        else:
            item["status"] = "matched" if is_matched else "open"
            item["last_updated"] = None
            item["note_count"] = 0
            item["has_history"] = False
            item["is_reclassified"] = False
        enriched.append(item)
    return enriched


def filter_and_sort_records(
    enriched_records: list[dict[str, Any]],
    *,
    q: str = "",
    category: str = "all",
    status: str = "all",
    sort_by: str = "difference",
    sort_dir: str = "desc",
    include_matched: bool = False,
) -> list[dict[str, Any]]:
    """Filter and sort reconciliation items using AND combination."""
    q_raw = q.strip().lower()
    q_norm = normalize_ref(q).lower() if q.strip() else ""
    cat_filter = (category or "all").strip().lower()
    status_filter = (status or "all").strip().lower()
    sort_key = (sort_by or "difference").strip().lower()
    reverse = (sort_dir or "desc").strip().lower() != "asc"

    filtered: list[dict[str, Any]] = []
    for item in enriched_records:
        if not include_matched and cat_filter != "matched" and item["category"] == "matched":
            continue
        if cat_filter not in ("", "all") and item["category"] != cat_filter:
            continue
        if status_filter not in ("", "all"):
            if status_filter == "unresolved":
                if item["category"] == "matched" or item["status"] not in ("open", "investigating"):
                    continue
            elif item["status"] != status_filter:
                continue
        if q_raw:
            ref_match = q_norm and q_norm in item["ref"].lower()
            disp_match = q_raw in item["display_ref"].lower()
            if not (ref_match or disp_match):
                continue
        filtered.append(item)

    if sort_key == "last_updated":
        if reverse:
            # Newest timestamps first; items with no activity ("n/a") always at bottom.
            filtered.sort(
                key=lambda x: (x["last_updated"] is not None, x["last_updated"] or "", x["difference"], x["ref"]),
                reverse=True,
            )
        else:
            # Oldest activity first; items with no activity ("n/a") at bottom.
            filtered.sort(
                key=lambda x: (0 if x["last_updated"] is not None else 1, x["last_updated"] or "", x["ref"])
            )
    else:
        filtered.sort(
            key=lambda x: (x["difference"], x["ref"]),
            reverse=reverse,
        )

    return filtered
