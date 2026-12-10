from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from enum import Enum


class Category(Enum):
    GROCERIES = "Groceries"
    TRANSPORT = "Transport"
    SHOPPING = "Shopping"
    UNCATEGORISED = "Uncategorised"
    REFUNDS = "Refunds"


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    booked_on: date
    amount: Decimal
    currency: str
    description: str


@dataclass(frozen=True)
class InvalidRow:
    line_number: int
    transaction_id: str
    reason: str
