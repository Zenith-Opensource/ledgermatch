"""Integer-only currency formatting (Indian digit grouping) and safe ratios."""

from __future__ import annotations


def _indian_group_digits(digits: str) -> str:
    """Group non-negative integer digit string using Indian numbering (##,##,###)."""
    if len(digits) <= 3:
        return digits
    head = digits[:-3]
    tail = digits[-3:]
    groups = []
    while len(head) > 2:
        groups.append(head[-2:])
        head = head[:-2]
    if head:
        groups.append(head)
    groups.reverse()
    return ",".join(groups) + "," + tail


def format_paise(paise: int) -> str:
    """Format an integer paise amount as INR with Indian digit grouping.

    Uses pure integer arithmetic (no floats). Omits fractional '.00' when
    exact rupees, and formats non-zero paise as '.XX'.
    Examples:
        0 -> '₹0'
        1000 -> '₹10'
        1050 -> '₹10.50'
        10000000 -> '₹1,00,000'
        123456750 -> '₹12,34,567.50'
        -500 -> '-₹5'
    """
    if isinstance(paise, bool) or not isinstance(paise, int):
        raise TypeError(f"paise must be an int, got {type(paise).__name__}")
    sign = "-" if paise < 0 else ""
    abs_val = -paise if paise < 0 else paise
    rupees = abs_val // 100
    rem = abs_val % 100
    grouped = _indian_group_digits(str(rupees))
    if rem == 0:
        return f"{sign}₹{grouped}"
    return f"{sign}₹{grouped}.{rem:02d}"


def format_settled(paise: int | None, missing_label: str = "No settlement row") -> str:
    """Format a settled paise value, showing missing_label when None."""
    if paise is None:
        return missing_label
    return format_paise(paise)


def safe_ratio(numerator: int, denominator: int, *, as_percent: bool = False, decimals: int = 1) -> float:
    """Compute numerator / denominator safely, returning 0.0 when denominator <= 0."""
    if denominator <= 0:
        return 0.0
    if as_percent:
        return round((numerator * 100) / denominator, decimals)
    return round(numerator / denominator, decimals)
