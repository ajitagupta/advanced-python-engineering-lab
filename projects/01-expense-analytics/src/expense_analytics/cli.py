import argparse
import sys
from pathlib import Path

from expense_analytics.aggregation import (
    totals_by_category_single_pass,
    totals_by_month_single_pass,
)
from expense_analytics.dedup import deduplicate
from expense_analytics.reader import read_transactions
from expense_analytics.report import format_report
from expense_analytics.rules import load_rules


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="expense-report",
        description="Monthly and category totals from a transaction CSV.",
    )
    parser.add_argument("csv", type=Path, help="transaction export")
    parser.add_argument("--rules", type=Path, required=True, help="keyword rules")
    parser.add_argument("--currency", default="CHF", help="report currency")
    args = parser.parse_args(argv)

    try:
        rules = load_rules(args.rules)
        read = read_transactions(args.csv, args.currency)
    except (OSError, ValueError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    dedup = deduplicate(read.transactions)
    print(
        format_report(
            args.currency,
            totals_by_month_single_pass(dedup.unique),
            totals_by_category_single_pass(dedup.unique, rules),
            dedup,
            read.invalid_rows,
        )
    )
    return 0
