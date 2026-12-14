"""Weekly totals and average pace per sport."""

from dataclasses import dataclass
from datetime import date, timedelta

from triathlon_report.models import Sport, Workout


@dataclass
class SportTotals:
    """Totals for one sport in one week. Not frozen: we add to it."""

    sessions: int = 0
    distance_m: int = 0
    duration_s: int = 0


def week_start(day: date) -> date:
    """The Monday of the week that contains this day."""
    return day - timedelta(days=day.weekday())  # weekday(): Monday 0 ... Sunday 6


def weekly_totals(workouts: list[Workout], monday: date) -> dict[Sport, SportTotals]:
    """Add up sessions, distance and time per sport for the week starting monday.

    Sports without a workout that week are left out.
    """
    totals: dict[Sport, SportTotals] = {}

    for workout in workouts:
        if week_start(workout.day) != monday:
            continue
        if workout.sport not in totals:
            totals[workout.sport] = SportTotals()
        sport_totals = totals[workout.sport]
        sport_totals.sessions += 1
        sport_totals.distance_m += workout.distance_m
        sport_totals.duration_s += workout.duration_s

    return totals


def seconds_per_km(totals: SportTotals) -> float:
    """Average running pace: seconds for one kilometre."""
    return totals.duration_s / totals.distance_m * 1000


def seconds_per_100m(totals: SportTotals) -> float:
    """Average swimming pace: seconds for 100 metres."""
    return totals.duration_s / totals.distance_m * 100


def km_per_hour(totals: SportTotals) -> float:
    """Average cycling speed."""
    return totals.distance_m / (1000 * totals.duration_s) * 3600
