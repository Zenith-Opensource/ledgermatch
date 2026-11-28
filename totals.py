def summarize_gaps(gaps):
    """Return (total_short, total_excess) from a list of integer gaps without netting."""
    total_short = 0
    total_excess = 0
    for gap in gaps:
        if gap > 0:
            total_short += gap
        elif gap < 0:
            total_excess += -gap
    return total_short, total_excess

