from decimal import Decimal
from pathlib import Path

from expense_analytics.aggregation import (
    totals_by_category,
    totals_by_category_single_pass,
    totals_by_month,
    totals_by_month_single_pass,
)
from expense_analytics.dedup import deduplicate
from expense_analytics.models import Category
from expense_analytics.reader import read_transactions
from expense_analytics.rules import load_rules

EXAMPLES = Path(__file__).parents[1] / "examples"
EXAMPLE = EXAMPLES / "transactions.csv"
RULES = load_rules(EXAMPLES / "rules.csv")


def test_example_file_gives_expected_totals() -> None:
    read = read_transactions(EXAMPLE, "CHF")
    unique = deduplicate(read.transactions).unique

    by_month = totals_by_month_single_pass(unique)
    by_category = totals_by_category_single_pass(unique, RULES)

    assert by_month == {"2027-01": Decimal("-229.60"), "2027-02": Decimal("-32.40")}
    assert by_category[Category.TRANSPORT] == Decimal("-89.00")
    assert by_category[Category.REFUNDS] == Decimal("25.00")


def test_single_pass_matches_baseline() -> None:
    unique = deduplicate(read_transactions(EXAMPLE, "CHF").transactions).unique
    assert totals_by_month_single_pass(unique) == totals_by_month(unique)
    assert totals_by_category_single_pass(unique, RULES) == totals_by_category(
        unique, RULES
    )
