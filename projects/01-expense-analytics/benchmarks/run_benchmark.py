"""Compare scan-per-month totals with single-pass totals.

Run from the repository root:
    uv run python projects/01-expense-analytics/benchmarks/run_benchmark.py
"""

import platform
import statistics
import time
from collections.abc import Callable
from decimal import Decimal

from expense_analytics.aggregation import totals_by_month, totals_by_month_single_pass
from expense_analytics.generate import generate_transactions
from expense_analytics.models import Transaction

SIZES = (1_000, 10_000, 100_000)
MONTHS = (1, 12, 120)
REPEATS = 3

Totals = Callable[[list[Transaction]], dict[str, Decimal]]


def median_time(function: Totals, transactions: list[Transaction]) -> float:
    """Median of a few runs, in milliseconds."""
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        function(transactions)
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def main() -> None:
    python = f"Python {platform.python_version()} on {platform.system()}"
    print(f"{python}, median of {REPEATS} runs")
    print()
    print("| Rows | Months | Scan (ms) | Single pass (ms) | Speed-up |")
    print("| ---: | ---: | ---: | ---: | ---: |")
    for size in SIZES:
        for months in MONTHS:
            transactions = generate_transactions(size, months)
            if totals_by_month(transactions) != totals_by_month_single_pass(
                transactions
            ):
                raise SystemExit("The two versions disagree")
            scan = median_time(totals_by_month, transactions)
            single = median_time(totals_by_month_single_pass, transactions)
            speed_up = scan / single
            print(
                f"| {size:,} | {months} | {scan:.1f} | {single:.1f} | {speed_up:.1f}x |"
            )


if __name__ == "__main__":
    main()
