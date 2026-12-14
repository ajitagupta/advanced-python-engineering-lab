from datetime import date
from pathlib import Path

import pytest
from triathlon_report.models import InvalidRow, Sport, Workout
from triathlon_report.reader import parse_duration, parse_row, read_log

EXAMPLE = Path(__file__).parent.parent / "examples" / "training.csv"


def row(**changes: str) -> dict[str, str]:
    base = {
        "date": "2026-12-07",
        "sport": "run",
        "distance_km": "10.5",
        "duration": "00:52:30",
    }
    return base | changes


def test_valid_row() -> None:
    assert parse_row(row()) == Workout(date(2026, 12, 7), Sport.RUN, 10_500, 3_150)


def test_sport_is_case_insensitive() -> None:
    assert parse_row(row(sport=" Swim ")).sport is Sport.SWIM


@pytest.mark.parametrize(
    ("text", "seconds"),
    [("00:00:01", 1), ("01:05:30", 3_930), ("10:00:00", 36_000)],
)
def test_parse_duration(text: str, seconds: int) -> None:
    assert parse_duration(text) == seconds


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"sport": ""}, "missing sport"),
        ({"date": "2026-13-01"}, "invalid date: 2026-13-01"),
        ({"sport": "yoga"}, "unknown sport: yoga"),
        ({"distance_km": "ten"}, "invalid distance: ten"),
        ({"distance_km": "0"}, "distance must be positive: 0"),
        ({"distance_km": "-5"}, "distance must be positive: -5"),
        ({"duration": "52:30"}, "invalid duration: 52:30"),
        ({"duration": "00:75:00"}, "invalid duration: 00:75:00"),
        ({"duration": "00:00:00"}, "duration must be positive: 00:00:00"),
    ],
)
def test_invalid_rows(changes: dict[str, str], reason: str) -> None:
    with pytest.raises(ValueError) as error:
        parse_row(row(**changes))
    assert str(error.value) == reason


def test_example_file() -> None:
    log = read_log(EXAMPLE)
    assert len(log.workouts) == 14
    assert log.duplicates == 1
    assert log.invalid == [
        InvalidRow(15, "unknown sport: yoga"),
        InvalidRow(18, "missing distance_km"),
        InvalidRow(19, "distance must be positive: -5"),
    ]
