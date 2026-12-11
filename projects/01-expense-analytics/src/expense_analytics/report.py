from decimal import Decimal

from expense_analytics.dedup import DedupResult
from expense_analytics.models import Category, InvalidRow

WIDTH = 16


def format_report(
    currency: str,
    by_month: dict[str, Decimal],
    by_category: dict[Category, Decimal],
    dedup: DedupResult,
    invalid_rows: list[InvalidRow],
) -> str:
    """Build the plain-text report. Does not print or read files."""
    total = sum(by_month.values(), Decimal("0.00"))
    lines = [f"Expense report ({currency})", "", "By month"]
    lines += [f"  {month:<{WIDTH}}{amount:>10}" for month, amount in by_month.items()]
    lines += ["", "By category"]
    lines += [
        f"  {category.value:<{WIDTH}}{amount:>10}"
        for category, amount in by_category.items()
    ]
    lines += ["", f"  {'Total':<{WIDTH}}{total:>10}", ""]
    lines.append(f"Skipped duplicates: {', '.join(dedup.duplicate_ids) or 'none'}")
    lines.append(
        f"Conflicting IDs (left out): {', '.join(dedup.conflict_ids) or 'none'}"
    )
    lines.append(f"Invalid rows: {len(invalid_rows) or 'none'}")
    lines += [
        f"  line {row.line_number} ({row.transaction_id or 'no ID'}): {row.reason}"
        for row in invalid_rows
    ]
    return "\n".join(lines)
