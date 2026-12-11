from decimal import Decimal

from expense_analytics.aggregation import (
    totals_by_category,
    totals_by_category_single_pass,
    totals_by_month,
    totals_by_month_single_pass,
)
from expense_analytics.generate import generate_transactions
from expense_analytics.models import Category

RULES = {"migros": Category.GROCERIES, "sbb": Category.TRANSPORT}
ZERO = Decimal("0.00")


def test_same_seed_gives_same_data() -> None:
    assert generate_transactions(100, 12) == generate_transactions(100, 12)


def test_totals_reconcile_on_generated_data() -> None:
    transactions = generate_transactions(2_000, 24)
    by_month = totals_by_month_single_pass(transactions)
    by_category = totals_by_category_single_pass(transactions, RULES)
    expected = sum((t.amount for t in transactions), ZERO)
    assert sum(by_month.values(), ZERO) == expected
    assert sum(by_category.values(), ZERO) == expected


def test_both_versions_agree_on_generated_data() -> None:
    transactions = generate_transactions(2_000, 24)
    assert totals_by_month_single_pass(transactions) == totals_by_month(transactions)
    assert totals_by_category_single_pass(transactions, RULES) == totals_by_category(
        transactions, RULES
    )
