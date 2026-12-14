"""Command-line tool: triathlon-report <file> --output report.html"""

import argparse
import sys
from datetime import date
from pathlib import Path

from triathlon_report.metrics import week_start
from triathlon_report.reader import FORMATS, read_log
from triathlon_report.report import build_report, latest_monday, render_html


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Weekly swim, bike and run report.")
    parser.add_argument("log", type=Path, help="training log (CSV)")
    parser.add_argument("--output", type=Path, default=Path("report.html"))
    parser.add_argument("--format", choices=sorted(FORMATS), default="simple")
    parser.add_argument(
        "--week",
        type=date.fromisoformat,
        help="any day of the week to report (YYYY-MM-DD); default: the latest week",
    )
    args = parser.parse_args(argv)

    try:
        log = read_log(args.log, args.format)
    except OSError as error:
        print(f"Can't read {args.log}: {error.strerror}", file=sys.stderr)
        return 1
    if not log.workouts:
        print("No valid workouts in the file.", file=sys.stderr)
        return 1

    monday = week_start(args.week) if args.week else latest_monday(log.workouts)
    week = build_report(log.workouts, monday)
    args.output.write_text(render_html(week, log), encoding="utf-8")

    print(f"Wrote the report for {week.monday} to {week.sunday} to {args.output}")
    for sport_row in week.rows:
        if sport_row.sessions:
            print(
                f"  {sport_row.sport}: {sport_row.sessions} "
                f"session{'' if sport_row.sessions == 1 else 's'}, "
                f"{sport_row.distance}, {sport_row.average}"
            )
    if log.duplicates:
        print(f"Repeated rows skipped: {log.duplicates}")
    if log.invalid:
        print(f"Rows that couldn't be used: {len(log.invalid)}")
        for invalid in log.invalid:
            print(f"  line {invalid.line_number}: {invalid.reason}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
