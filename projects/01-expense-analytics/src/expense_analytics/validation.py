from datetime import date
from decimal import Decimal, InvalidOperation

from expense_analytics.models import InvalidRow, Transaction

CENT = Decimal("0.01")
REQUIRED_FIELDS = ("transaction_id", "date", "amount", "currency", "description")


def parse_row(
    row: dict[str, str], line_number: int, currency: str
) -> Transaction | InvalidRow:
    """Turn one CSV row into a Transaction, or explain why it is invalid."""
    transaction_id = row.get("transaction_id", "").strip()
    missing = [name for name in REQUIRED_FIELDS if not row.get(name, "").strip()]
    if missing:
        return InvalidRow(line_number, transaction_id, f"missing {', '.join(missing)}")

    raw_date = row["date"].strip()
    try:
        booked_on = date.fromisoformat(raw_date)
    except ValueError:
        return InvalidRow(
            line_number, transaction_id, f'date "{raw_date}" is not YYYY-MM-DD'
        )

    raw_amount = row["amount"].strip()
    try:
        amount = Decimal(raw_amount)
    except InvalidOperation:
        return InvalidRow(
            line_number, transaction_id, f'amount "{raw_amount}" is not a number'
        )
    if not amount.is_finite():
        return InvalidRow(
            line_number, transaction_id, f'amount "{raw_amount}" is not a number'
        )
    if amount != amount.quantize(CENT):
        return InvalidRow(
            line_number,
            transaction_id,
            f'amount "{raw_amount}" has more than two decimal places',
        )

    row_currency = row["currency"].strip()
    if row_currency != currency:
        return InvalidRow(
            line_number,
            transaction_id,
            f'currency "{row_currency}" is not the report currency',
        )

    return Transaction(
        transaction_id=transaction_id,
        booked_on=booked_on,
        amount=amount.quantize(CENT),
        currency=row_currency,
        description=row["description"].strip(),
    )
