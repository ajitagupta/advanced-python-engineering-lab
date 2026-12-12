from dataclasses import dataclass


@dataclass(frozen=True)
class PageRecord:
    file: str
    page: int
    text: str


@dataclass(frozen=True)
class FailedFile:
    file: str
    reason: str
