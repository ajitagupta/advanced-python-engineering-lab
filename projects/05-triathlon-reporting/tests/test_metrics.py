from datetime import date

import pytest
from triathlon_report.metrics import (
    SportTotals,
    km_per_hour,
    seconds_per_100m,
    seconds_per_km,
    week_start,
    weekly_totals,
)
from triathlon_report.models import Sport, Workout

MONDAY = date(2026, 12, 7)


def run(day: int, metres: int, seconds: int) -> Workout:
    return Workout(date(2026, 12, day), Sport.RUN, metres, seconds)


@pytest.mark.parametrize("day", range(7, 14))  # Monday 7 to Sunday 13 December
def test_every_day_belongs_to_its_monday(day: int) -> None:
    assert week_start(date(2026, 12, day)) == MONDAY


def test_sunday_and_monday_are_in_different_weeks() -> None:
    assert week_start(date(2026, 12, 6)) == date(2026, 11, 30)
    assert week_start(date(2026, 12, 14)) == date(2026, 12, 14)


def test_weekly_totals_adds_up_per_sport() -> None:
    workouts = [
        run(7, 10_000, 3_000),
        run(9, 2_000, 840),
        Workout(date(2026, 12, 8), Sport.SWIM, 1_500, 1_800),
        run(14, 5_000, 1_500),  # next week: not counted
    ]
    assert weekly_totals(workouts, MONDAY) == {
        Sport.RUN: SportTotals(sessions=2, distance_m=12_000, duration_s=3_840),
        Sport.SWIM: SportTotals(sessions=1, distance_m=1_500, duration_s=1_800),
    }


def test_week_without_workouts_is_empty() -> None:
    assert weekly_totals([run(7, 10_000, 3_000)], date(2026, 11, 30)) == {}


def test_pace_uses_totals_not_the_average_of_paces() -> None:
    # 10 km at 5:00 /km and 2 km at 7:00 /km: 64 minutes for 12 km
    totals = weekly_totals([run(7, 10_000, 3_000), run(9, 2_000, 840)], MONDAY)
    assert seconds_per_km(totals[Sport.RUN]) == 320  # 5:20 /km, not 6:00


def test_swim_pace() -> None:
    assert seconds_per_100m(SportTotals(1, 2_000, 2_400)) == 120  # 2:00 /100 m


def test_bike_speed() -> None:
    assert km_per_hour(SportTotals(1, 60_000, 7_200)) == 30
