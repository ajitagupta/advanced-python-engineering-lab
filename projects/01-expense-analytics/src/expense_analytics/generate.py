import random
from datetime import date
from decimal import Decimal

from expense_analytics.models import Transaction

DESCRIPTIONS = ("Migros", "Coop", "SBB Ticket", "Zalando Order", "Bakery")


def generate_transactions(count: int, months: int, seed: int = 42) -> list[Transaction]:
    """Random but repeatable transactions spread over the given number of months."""
    rng = random.Random(seed)
    transactions = []
    for number in range(count):
        month_index = rng.randrange(months)
        booked_on = date(
            2027 + month_index // 12, month_index % 12 + 1, rng.randint(1, 28)
        )
        amount = Decimal(rng.randint(100, 20_000)).scaleb(-2)
        if rng.random() < 0.9:
            amount = -amount
        transactions.append(
            Transaction(
                f"G{number:07d}", booked_on, amount, "CHF", rng.choice(DESCRIPTIONS)
            )
        )
    return transactions
