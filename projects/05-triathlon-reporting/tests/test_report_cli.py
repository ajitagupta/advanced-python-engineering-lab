from datetime import date
from pathlib import Path

import pytest
from triathlon_report.cli import main
from triathlon_report.models import Sport, TrainingLog, Workout
from triathlon_report.report import (
    build_report,
    format_change,
    format_pace,
    format_time,
    render_html,
)

EXAMPLES = Path(__file__).parent.parent / "examples"


def test_format_time_and_pace() -> None:
    assert format_time(3_930) == "1:05:30"
    assert format_pace(320) == "5:20"


@pytest.mark.parametrize(
    ("this_week", "last_week", "expected"),
    [
        (12_000, 10_000, ("+20 %", "up")),
        (5_000, 10_000, ("-50 %", "down")),
        (5_000, 0, ("new", "up")),
        (10_000, 10_000, ("±0 %", "muted")),
        (10_020, 10_000, ("±0 %", "muted")),  # +0.2 % rounds to 0
        (0, 0, ("–", "muted")),
    ],
)
def test_format_change(
    this_week: int, last_week: int, expected: tuple[str, str]
) -> None:
    assert format_change(this_week, last_week) == expected


def test_week_without_swimming_shows_a_row_with_no_sessions() -> None:
    workouts = [Workout(date(2026, 12, 7), Sport.RUN, 10_000, 3_000)]
    week = build_report(workouts, date(2026, 12, 7))
    assert [row.sport for row in week.rows] == ["Swim", "Bike", "Run"]
    assert week.rows[0].sessions == 0
    assert week.rows[2].average == "5:00 /km"


def test_html_escapes_text() -> None:
    workouts = [Workout(date(2026, 12, 7), Sport.RUN, 10_000, 3_000)]
    week = build_report(workouts, date(2026, 12, 7))
    log = TrainingLog(workouts, [], 0)
    assert "<table>" in render_html(week, log)


def test_cli_writes_report(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    output = tmp_path / "report.html"
    code = main([str(EXAMPLES / "training.csv"), "--output", str(output)])
    assert code == 0
    html = output.read_text(encoding="utf-8")
    assert "2026-12-07 to 2026-12-13" in html
    assert "Line 15: unknown sport: yoga" in html
    printed = capsys.readouterr().out
    assert "Run: 3 sessions, 46.0 km, 5:31 /km" in printed
    assert "Repeated rows skipped: 1" in printed


def test_cli_chooses_week(tmp_path: Path) -> None:
    output = tmp_path / "report.html"
    args = [str(EXAMPLES / "training.csv"), "--output", str(output)]
    assert main([*args, "--week", "2026-12-02"]) == 0
    assert "2026-11-30 to 2026-12-06" in output.read_text(encoding="utf-8")


def test_cli_app_format(tmp_path: Path) -> None:
    output = tmp_path / "report.html"
    log = str(EXAMPLES / "app_export.csv")
    assert main([log, "--format", "app", "--output", str(output)]) == 0


def test_cli_missing_file(tmp_path: Path) -> None:
    assert main([str(tmp_path / "nope.csv")]) == 1
