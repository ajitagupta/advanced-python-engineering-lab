from dataclasses import dataclass
from enum import Enum


class Status(Enum):
    PENDING = "pending"
    CLAIMED = "claimed"
    DONE = "done"


@dataclass(frozen=True)
class Task:
    task_id: str
    priority: int
    depends_on: frozenset[str]
