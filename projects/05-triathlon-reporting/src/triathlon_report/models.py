from dataclasses import dataclass
from datetime import date
from enum import Enum


class Sport(Enum):
    SWIM = "swim"
    BIKE = "bike"
    RUN = "run"


@dataclass(frozen=True)
class Workout:
    day: date
    sport: Sport
    distance_m: int  # whole metres: exact, unlike 10.5 km as a float
    duration_s: int  # whole seconds


@dataclass(frozen=True)
class InvalidRow:
    line_number: int
    reason: str


@dataclass(frozen=True)
class TrainingLog:
    """Everything read from one file."""

    workouts: list[Workout]
    invalid: list[InvalidRow]
    duplicates: int  # exact repeats of an earlier row, counted once
