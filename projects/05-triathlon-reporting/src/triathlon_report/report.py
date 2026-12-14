"""Turn weekly totals into text for the report, and render the HTML."""

from dataclasses import dataclass
from datetime import date, timedelta

from jinja2 import Environment, PackageLoader

from triathlon_report.metrics import (
    SportTotals,
    km_per_hour,
    seconds_per_100m,
    seconds_per_km,
    week_start,
    weekly_totals,
)
from triathlon_report.models import Sport, TrainingLog, Workout


@dataclass(frozen=True)
class ReportRow:
    sport: str
    sessions: int
    distance: str
    time: str
    average: str
    change: str
    change_class: str  # "up", "down" or "muted": only used for the colour


@dataclass(frozen=True)
class WeekReport:
    monday: date
    sunday: date
    previous_monday: date
    rows: list[ReportRow]
    total_sessions: int
    total_time: str


def format_time(seconds: float) -> str:
    """3_930 -> "1:05:30"."""
    whole = round(seconds)
    return f"{whole // 3600}:{whole % 3600 // 60:02d}:{whole % 60:02d}"


def format_pace(seconds: float) -> str:
    """320.0 -> "5:20"."""
    whole = round(seconds)
    return f"{whole // 60}:{whole % 60:02d}"


def format_average(sport: Sport, totals: SportTotals) -> str:
    if sport is Sport.SWIM:
        return f"{format_pace(seconds_per_100m(totals))} /100 m"
    if sport is Sport.BIKE:
        return f"{km_per_hour(totals):.1f} km/h"
    return f"{format_pace(seconds_per_km(totals))} /km"


def format_change(this_week_m: int, last_week_m: int) -> tuple[str, str]:
    if this_week_m == 0 and last_week_m == 0:
        return "–", "muted"
    if last_week_m == 0:
        return "new", "up"
    percent = round((this_week_m - last_week_m) / last_week_m * 100)
    if percent == 0:
        return "±0 %", "muted"
    return f"{percent:+d} %", "up" if percent > 0 else "down"


def latest_monday(workouts: list[Workout]) -> date:
    """The Monday of the latest week that has a workout."""
    return week_start(max(workout.day for workout in workouts))


def build_report(workouts: list[Workout], monday: date) -> WeekReport:
    this_week = weekly_totals(workouts, monday)
    previous_monday = monday - timedelta(days=7)
    last_week = weekly_totals(workouts, previous_monday)

    rows = []
    for sport in Sport:  # always swim, bike, run, in this order
        totals = this_week.get(sport, SportTotals())
        before = last_week.get(sport, SportTotals())
        change, change_class = format_change(totals.distance_m, before.distance_m)
        rows.append(
            ReportRow(
                sport=sport.value.capitalize(),
                sessions=totals.sessions,
                distance=f"{totals.distance_m / 1000:.1f} km",
                time=format_time(totals.duration_s),
                average=format_average(sport, totals) if totals.sessions else "",
                change=change,
                change_class=change_class,
            )
        )

    return WeekReport(
        monday=monday,
        sunday=monday + timedelta(days=6),
        previous_monday=previous_monday,
        rows=rows,
        total_sessions=sum(t.sessions for t in this_week.values()),
        total_time=format_time(sum(t.duration_s for t in this_week.values())),
    )


def render_html(week: WeekReport, log: TrainingLog) -> str:
    environment = Environment(loader=PackageLoader("triathlon_report"), autoescape=True)
    template = environment.get_template("weekly.html")
    return template.render(week=week, invalid=log.invalid, duplicates=log.duplicates)
