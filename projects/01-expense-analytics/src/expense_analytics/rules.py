import csv
from pathlib import Path

from expense_analytics.models import Category

Rules = dict[str, Category]


def load_rules(path: Path) -> Rules:
    """Read keyword,category rows. Unknown categories stop with a clear error."""
    rules: Rules = {}
    with path.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            keyword = (row.get("keyword") or "").strip().lower()
            name = (row.get("category") or "").strip()
            try:
                category = Category(name)
            except ValueError:
                raise ValueError(f'{path.name}: unknown category "{name}"') from None
            if keyword:
                rules[keyword] = category
    return rules
