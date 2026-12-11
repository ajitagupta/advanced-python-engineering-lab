from datetime import date
from decimal import Decimal

from expense_analytics.dedup import deduplicate
from expense_analytics.models import Transaction


def make(transaction_id: str, amount: str) -> Transaction:
    return Transaction(
        transaction_id, date(2027, 1, 5), Decimal(amount), "CHF", "SBB Ticket Bern"
    )


def test_identical_repeat_is_counted_once() -> None:
    result = deduplicate([make("T002", "-89.00"), make("T002", "-89.00")])
    assert result.unique == [make("T002", "-89.00")]
    assert result.duplicate_ids == ["T002"]
    assert result.conflict_ids == []


def test_conflicting_rows_are_both_left_out() -> None:
    result = deduplicate(
        [make("T001", "-1.00"), make("T007", "-50.00"), make("T007", "-55.00")]
    )
    assert result.unique == [make("T001", "-1.00")]
    assert result.conflict_ids == ["T007"]


def test_order_of_first_appearance_is_kept() -> None:
    rows = [make("T003", "-3.00"), make("T001", "-1.00"), make("T003", "-3.00")]
    result = deduplicate(rows)
    assert [t.transaction_id for t in result.unique] == ["T003", "T001"]


def test_no_duplicates_leaves_input_unchanged() -> None:
    rows = [make("T001", "-1.00"), make("T002", "-2.00")]
    result = deduplicate(rows)
    assert result.unique == rows
    assert result.duplicate_ids == []
