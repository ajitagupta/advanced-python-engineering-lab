import csv
from dataclasses import dataclass, field
from pathlib import Path

from expense_analytics.models import InvalidRow, Transaction
from expense_analytics.validation import REQUIRED_FIELDS, parse_row


@dataclass
class ReadResult:
    transactions: list[Transaction] = field(default_factory=list)
    invalid_rows: list[InvalidRow] = field(default_factory=list)


def read_transactions(path: Path, currency: str) -> ReadResult:
    """Read a CSV file and split its rows into transactions and invalid rows."""
    result = ReadResult()
    with path.open(newline="", encoding="utf-8-sig") as file:
        reader = csv.DictReader(file)
        missing = [
            name for name in REQUIRED_FIELDS if name not in (reader.fieldnames or [])
        ]
        if missing:
            raise ValueError(f"{path.name}: missing columns {', '.join(missing)}")

        for row in reader:
            clean = {key: value or "" for key, value in row.items() if key is not None}
            parsed = parse_row(clean, reader.line_num, currency)
            if isinstance(parsed, Transaction):
                result.transactions.append(parsed)
            else:
                result.invalid_rows.append(parsed)
    return result
