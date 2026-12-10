from decimal import Decimal
from pathlib import Path

import pytest
from expense_analytics.models import InvalidRow
from expense_analytics.reader import read_transactions

HEADER = "transaction_id,date,amount,currency,description\n"


def write_csv(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "transactions.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_rows_are_split_into_valid_and_invalid(tmp_path: Path) -> None:
    path = write_csv(
        tmp_path,
        HEADER
        + "T001,2027-01-03,-45.60,CHF,Migros Zürich HB\n"
        + "T002,2027-01-05,abc,CHF,SBB Ticket Bern\n"
        + "T003,2027-01-09,-120.00,CHF,Zalando Order\n",
    )
    result = read_transactions(path, "CHF")
    assert [t.transaction_id for t in result.transactions] == ["T001", "T003"]
    assert result.invalid_rows == [
        InvalidRow(3, "T002", 'amount "abc" is not a number')
    ]


def test_header_only_gives_empty_result(tmp_path: Path) -> None:
    result = read_transactions(write_csv(tmp_path, HEADER), "CHF")
    assert result.transactions == []
    assert result.invalid_rows == []


def test_missing_column_stops_reading(tmp_path: Path) -> None:
    path = write_csv(tmp_path, "transaction_id,date,amount,description\n")
    with pytest.raises(ValueError, match="missing columns currency"):
        read_transactions(path, "CHF")


def test_short_row_is_invalid_not_a_crash(tmp_path: Path) -> None:
    path = write_csv(tmp_path, HEADER + "T001,2027-01-03,-45.60\n")
    result = read_transactions(path, "CHF")
    assert result.invalid_rows == [
        InvalidRow(2, "T001", "missing currency, description")
    ]


def test_excel_bom_is_ignored(tmp_path: Path) -> None:
    path = tmp_path / "excel.csv"
    path.write_text(
        HEADER + "T001,2027-01-03,-45.60,CHF,Migros\n", encoding="utf-8-sig"
    )
    result = read_transactions(path, "CHF")
    assert result.transactions[0].amount == Decimal("-45.60")
