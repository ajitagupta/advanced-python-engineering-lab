from datetime import date
from decimal import Decimal

from expense_analytics.models import InvalidRow, Transaction
from expense_analytics.validation import parse_row


def make_row(**changes: str) -> dict[str, str]:
    row = {
        "transaction_id": "T001",
        "date": "2027-01-03",
        "amount": "-45.60",
        "currency": "CHF",
        "description": "Migros Zürich HB",
    }
    row.update(changes)
    return row


def test_valid_row_becomes_transaction() -> None:
    assert parse_row(make_row(), 2, "CHF") == Transaction(
        "T001", date(2027, 1, 3), Decimal("-45.60"), "CHF", "Migros Zürich HB"
    )


def test_amount_is_normalised_to_two_places() -> None:
    result = parse_row(make_row(amount="-89.0"), 2, "CHF")
    assert isinstance(result, Transaction)
    assert str(result.amount) == "-89.00"


def test_more_than_two_decimal_places_is_invalid() -> None:
    result = parse_row(make_row(amount="-89.005"), 5, "CHF")
    assert result == InvalidRow(
        5, "T001", 'amount "-89.005" has more than two decimal places'
    )


def test_text_amount_is_invalid() -> None:
    result = parse_row(make_row(amount="abc"), 3, "CHF")
    assert result == InvalidRow(3, "T001", 'amount "abc" is not a number')


def test_nan_amount_is_invalid() -> None:
    result = parse_row(make_row(amount="NaN"), 3, "CHF")
    assert result == InvalidRow(3, "T001", 'amount "NaN" is not a number')


def test_bad_date_is_invalid() -> None:
    result = parse_row(make_row(date="03.01.2027"), 4, "CHF")
    assert result == InvalidRow(4, "T001", 'date "03.01.2027" is not YYYY-MM-DD')


def test_missing_fields_are_listed() -> None:
    result = parse_row(make_row(transaction_id="", description=" "), 6, "CHF")
    assert result == InvalidRow(6, "", "missing transaction_id, description")


def test_other_currency_is_invalid() -> None:
    result = parse_row(make_row(currency="EUR"), 7, "CHF")
    assert result == InvalidRow(7, "T001", 'currency "EUR" is not the report currency')


def test_spaces_around_amount_are_removed() -> None:
    result = parse_row(make_row(amount=" -12.30 "), 8, "CHF")
    assert isinstance(result, Transaction)
    assert result.amount == Decimal("-12.30")
