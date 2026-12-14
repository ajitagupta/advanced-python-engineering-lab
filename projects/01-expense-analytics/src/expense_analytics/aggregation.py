"""Totals per month and per category.

Two versions of each, compared in the experiment:
- scan: one pass over all rows for every month or category (the baseline)
- single pass: every row is read once and added to a dictionary
"""

from datetime import date
from decimal import Decimal

from expense_analytics.models import Category, Transaction
from expense_analytics.rules import Rules

ZERO = Decimal("0.00")


def categorise(transaction: Transaction, rules: Rules) -> Category:
    """Pick a category from keywords in the description.

    Positive amounts are refunds. The first matching keyword wins.
    """
    if transaction.amount > 0:
        return Category.REFUNDS
    text = transaction.description.lower()
    for keyword, category in rules.items():
        if keyword in text:
            return category
    return Category.UNCATEGORISED


def month_of(booked_on: date) -> str:
    """Month key such as "2027-01". Keys in this format sort by date."""
    return f"{booked_on.year:04d}-{booked_on.month:02d}"


def totals_by_month(transactions: list[Transaction]) -> dict[str, Decimal]:
    """Total per month, oldest first. Only months with transactions appear."""
    months: list[str] = []
    for transaction in transactions:
        month = month_of(transaction.booked_on)
        if month not in months:
            months.append(month)
    months.sort()

    totals: dict[str, Decimal] = {}
    for month in months:
        total = ZERO
        for transaction in transactions:
            if month_of(transaction.booked_on) == month:
                total += transaction.amount
        totals[month] = total
    return totals


def totals_by_category(
    transactions: list[Transaction], rules: Rules
) -> dict[Category, Decimal]:
    """Total per category, in enum order. Every category appears, even with 0.00."""
    totals: dict[Category, Decimal] = {}
    for category in Category:
        total = ZERO
        for transaction in transactions:
            if categorise(transaction, rules) is category:
                total += transaction.amount
        totals[category] = total
    return totals


def totals_by_month_single_pass(transactions: list[Transaction]) -> dict[str, Decimal]:
    """Same result as totals_by_month, in one pass with a dictionary."""
    totals: dict[str, Decimal] = {}
    for transaction in transactions:
        month = month_of(transaction.booked_on)
        totals[month] = totals.get(month, ZERO) + transaction.amount
    return dict(sorted(totals.items()))


def totals_by_category_single_pass(
    transactions: list[Transaction], rules: Rules
) -> dict[Category, Decimal]:
    """Same result as totals_by_category, in one pass with a dictionary."""
    totals = {category: ZERO for category in Category}
    for transaction in transactions:
        totals[categorise(transaction, rules)] += transaction.amount
    return totals
