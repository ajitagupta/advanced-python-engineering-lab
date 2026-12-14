from datetime import date
from pathlib import Path

import pytest
from triathlon_report.models import InvalidRow, Sport, Workout
from triathlon_report.reader import parse_app_row, read_log

EXAMPLE = Path(__file__).parent.parent / "examples" / "app_export.csv"


def test_app_row() -> None:
    row = {
        "start_time": "2026-12-08T18:10:00",
        "activity_type": "Run",
        "distance_m": "12004.6",
        "moving_time_s": "3744",
    }
    assert parse_app_row(row) == Workout(date(2026, 12, 8), Sport.RUN, 12_005, 3_744)


def test_ride_is_bike() -> None:
    row = {
        "start_time": "2026-12-09T07:00:00",
        "activity_type": "Ride",
        "distance_m": "45000",
        "moving_time_s": "5040",
    }
    assert parse_app_row(row).sport is Sport.BIKE


@pytest.mark.parametrize(
    ("changes", "reason"),
    [
        ({"activity_type": "Walk"}, "unknown sport: Walk"),
        ({"start_time": "yesterday"}, "invalid start_time: yesterday"),
        ({"moving_time_s": "0"}, "duration must be positive: 1000 m, 0 s"),
        ({"distance_m": ""}, "missing distance_m"),
    ],
)
def test_invalid_app_rows(changes: dict[str, str], reason: str) -> None:
    row = {
        "start_time": "2026-12-08T18:10:00",
        "activity_type": "Run",
        "distance_m": "1000",
        "moving_time_s": "300",
    } | changes
    with pytest.raises(ValueError) as error:
        parse_app_row(row)
    assert str(error.value) == reason


def test_example_app_file() -> None:
    log = read_log(EXAMPLE, "app")
    assert len(log.workouts) == 5
    assert log.invalid == [InvalidRow(7, "unknown sport: Walk")]
