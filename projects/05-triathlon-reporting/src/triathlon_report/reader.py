"""Read training logs. Each supported file format has one parse function.

Adding a format means: write a parse function for one row, add it to FORMATS.
Nothing else changes: duplicates, invalid rows, metrics and the report are shared.
"""

import csv
from collections.abc import Callable
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path

from triathlon_report.models import InvalidRow, Sport, TrainingLog, Workout

ParseRow = Callable[[dict[str, str]], Workout]


def require(row: dict[str, str], columns: tuple[str, ...]) -> None:
    for column in columns:
        if not (row.get(column) or "").strip():
            raise ValueError(f"missing {column}")


def check_positive(distance_m: int, duration_s: int, row_text: str) -> None:
    if distance_m <= 0:
        raise ValueError(f"distance must be positive: {row_text}")
    if duration_s <= 0:
        raise ValueError(f"duration must be positive: {row_text}")


# --- Format 1: our own CSV --------------------------------------------------
# date,sport,distance_km,duration
# 2026-12-07,run,10.5,00:52:30


def parse_duration(text: str) -> int:
    """Turn "01:05:30" into seconds. Raises ValueError if it isn't hh:mm:ss."""
    parts = text.split(":")
    if len(parts) != 3 or not all(part.isdigit() for part in parts):
        raise ValueError(f"invalid duration: {text}")
    hours, minutes, seconds = (int(part) for part in parts)
    if minutes >= 60 or seconds >= 60:
        raise ValueError(f"invalid duration: {text}")
    return hours * 3600 + minutes * 60 + seconds


def parse_row(row: dict[str, str]) -> Workout:
    """Turn one row of our own CSV into a Workout. Raises ValueError."""
    require(row, ("date", "sport", "distance_km", "duration"))

    try:
        day = date.fromisoformat(row["date"].strip())
    except ValueError:
        raise ValueError(f"invalid date: {row['date']}") from None

    try:
        sport = Sport(row["sport"].strip().lower())
    except ValueError:
        raise ValueError(f"unknown sport: {row['sport']}") from None

    try:
        # Decimal, so "1.5" km becomes exactly 1500 m
        distance_m = round(Decimal(row["distance_km"].strip()) * 1000)
    except InvalidOperation:
        raise ValueError(f"invalid distance: {row['distance_km']}") from None
    if distance_m <= 0:
        raise ValueError(f"distance must be positive: {row['distance_km']}")

    duration_s = parse_duration(row["duration"].strip())
    if duration_s <= 0:
        raise ValueError(f"duration must be positive: {row['duration']}")

    return Workout(day, sport, distance_m, duration_s)


# --- Format 2: a sports app's export ------------------------------------------
# start_time,activity_type,distance_m,moving_time_s
# 2026-12-07T06:30:00,Run,10512.3,3150

APP_SPORTS = {"swim": Sport.SWIM, "ride": Sport.BIKE, "run": Sport.RUN}


def parse_app_row(row: dict[str, str]) -> Workout:
    """Turn one row of the app export into a Workout. Raises ValueError."""
    require(row, ("start_time", "activity_type", "distance_m", "moving_time_s"))

    try:
        day = datetime.fromisoformat(row["start_time"].strip()).date()
    except ValueError:
        raise ValueError(f"invalid start_time: {row['start_time']}") from None

    sport = APP_SPORTS.get(row["activity_type"].strip().lower())
    if sport is None:
        raise ValueError(f"unknown sport: {row['activity_type']}")

    try:
        distance_m = round(Decimal(row["distance_m"].strip()))
        duration_s = int(row["moving_time_s"].strip())
    except InvalidOperation, ValueError:
        raise ValueError("invalid distance or time") from None
    check_positive(distance_m, duration_s, f"{distance_m} m, {duration_s} s")

    return Workout(day, sport, distance_m, duration_s)


FORMATS: dict[str, ParseRow] = {
    "simple": parse_row,
    "app": parse_app_row,
}


# --- Shared for every format ------------------------------------------------


def read_log(path: Path, file_format: str = "simple") -> TrainingLog:
    """Read all rows; keep valid ones, list invalid ones, count exact repeats."""
    parse = FORMATS[file_format]
    workouts: list[Workout] = []
    invalid: list[InvalidRow] = []
    seen: set[Workout] = set()
    duplicates = 0

    with path.open(newline="", encoding="utf-8") as file:
        # line 1 is the header, so the first data row is line 2
        for line_number, row in enumerate(csv.DictReader(file), start=2):
            try:
                workout = parse(row)
            except ValueError as error:
                invalid.append(InvalidRow(line_number, str(error)))
                continue
            if workout in seen:
                duplicates += 1
                continue
            seen.add(workout)
            workouts.append(workout)

    return TrainingLog(workouts, invalid, duplicates)
