from dataclasses import dataclass


@dataclass(frozen=True)
class RaceResult:
    url: str
    athlete: str
    discipline: str
    time: str


@dataclass(frozen=True)
class FailedUrl:
    url: str
    reason: str
