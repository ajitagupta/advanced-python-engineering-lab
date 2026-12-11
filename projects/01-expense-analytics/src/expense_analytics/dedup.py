from dataclasses import dataclass, field

from expense_analytics.models import Transaction


@dataclass
class DedupResult:
    unique: list[Transaction] = field(default_factory=list)
    duplicate_ids: list[str] = field(default_factory=list)
    conflict_ids: list[str] = field(default_factory=list)


def deduplicate(transactions: list[Transaction]) -> DedupResult:
    """Count identical repeats once and leave out IDs with conflicting data."""
    first_by_id: dict[str, Transaction] = {}
    duplicate_ids: list[str] = []
    conflict_ids: set[str] = set()

    for transaction in transactions:
        first = first_by_id.get(transaction.transaction_id)
        if first is None:
            first_by_id[transaction.transaction_id] = transaction
        elif first == transaction:
            duplicate_ids.append(transaction.transaction_id)
        else:
            conflict_ids.add(transaction.transaction_id)

    unique = [t for t in first_by_id.values() if t.transaction_id not in conflict_ids]
    return DedupResult(unique, duplicate_ids, sorted(conflict_ids))
