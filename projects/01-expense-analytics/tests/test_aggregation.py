from datetime import date
from decimal import Decimal

from expense_analytics.aggregation import (
    categorise,
    totals_by_category,
    totals_by_month,
)
from expense_analytics.models import Category, Transaction

RULES = {
    "migros": Category.GROCERIES,
    "coop": Category.GROCERIES,
    "sbb": Category.TRANSPORT,
    "zalando": Category.SHOPPING,
}


def make(amount: str, description: str, booked_on: str = "2027-01-03") -> Transaction:
    return Transaction(
        "T001", date.fromisoformat(booked_on), Decimal(amount), "CHF", description
    )


def test_keywords_pick_category() -> None:
    assert categorise(make("-1.00", "Coop Oerlikon"), RULES) is Category.GROCERIES
    assert categorise(make("-1.00", "SBB Ticket Bern"), RULES) is Category.TRANSPORT
    assert categorise(make("-1.00", "Bakery"), RULES) is Category.UNCATEGORISED


def test_positive_amount_is_refund_even_with_keyword() -> None:
    assert categorise(make("25.00", "Zalando Refund"), RULES) is Category.REFUNDS


def test_month_totals_are_sorted_and_separate() -> None:
    transactions = [
        make("-10.00", "Coop", "2027-02-01"),
        make("-1.50", "Coop", "2027-01-31"),
        make("-2.25", "SBB", "2027-01-01"),
    ]
    assert totals_by_month(transactions) == {
        "2027-01": Decimal("-3.75"),
        "2027-02": Decimal("-10.00"),
    }


def test_every_category_is_listed() -> None:
    totals = totals_by_category([make("-0.10", "Migros"), make("-0.20", "Coop")], RULES)
    assert list(totals) == list(Category)
    assert totals[Category.GROCERIES] == Decimal("-0.30")
    assert totals[Category.SHOPPING] == Decimal("0.00")


def test_no_transactions_gives_no_months() -> None:
    assert totals_by_month([]) == {}


def test_month_and_category_totals_agree() -> None:
    transactions = [
        make("-45.60", "Migros", "2027-01-03"),
        make("25.00", "Zalando Refund", "2027-01-15"),
        make("-32.40", "Unknown shop", "2027-02-02"),
    ]
    by_month = sum(totals_by_month(transactions).values(), Decimal("0.00"))
    by_category = sum(totals_by_category(transactions, RULES).values(), Decimal("0.00"))
    assert by_month == by_category == Decimal("-53.00")
