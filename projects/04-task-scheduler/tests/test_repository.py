import sqlite3
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from task_scheduler.graph import PlanError
from task_scheduler.models import Status, Task
from task_scheduler.repository import (
    TaskError,
    claim_next,
    complete,
    connect,
    get_statuses,
    save_plan,
)

RELEASE = [
    Task("build", 2, frozenset()),
    Task("lint", 1, frozenset()),
    Task("test", 1, frozenset({"build"})),
    Task("deploy", 1, frozenset({"test", "lint"})),
]


@pytest.fixture
def db(tmp_path: Path) -> sqlite3.Connection:
    return connect(tmp_path / "tasks.db")


def test_saved_plan_starts_pending(db: sqlite3.Connection) -> None:
    save_plan(db, RELEASE)
    assert get_statuses(db) == {
        "build": Status.PENDING,
        "deploy": Status.PENDING,
        "lint": Status.PENDING,
        "test": Status.PENDING,
    }


def test_second_plan_is_rejected(db: sqlite3.Connection) -> None:
    save_plan(db, RELEASE)
    with pytest.raises(PlanError, match="already exists"):
        save_plan(db, [Task("other", 1, frozenset())])
    assert "other" not in get_statuses(db)


def test_invalid_plan_saves_nothing(db: sqlite3.Connection) -> None:
    cycle = [Task("a", 1, frozenset({"b"})), Task("b", 1, frozenset({"a"}))]
    with pytest.raises(PlanError, match="cycle"):
        save_plan(db, cycle)
    assert get_statuses(db) == {}


def test_plan_survives_reconnect(tmp_path: Path) -> None:
    save_plan(connect(tmp_path / "tasks.db"), RELEASE)
    assert len(get_statuses(connect(tmp_path / "tasks.db"))) == 4


def test_claims_follow_priority_and_dependencies(db: sqlite3.Connection) -> None:
    save_plan(db, RELEASE)
    assert claim_next(db) == "lint"  # priority 1, ready
    assert claim_next(db) == "build"  # test and deploy are still waiting
    assert claim_next(db) is None  # nothing else is ready
    complete(db, "build")
    assert claim_next(db) == "test"
    complete(db, "test")
    assert claim_next(db) is None  # deploy still waits for lint
    complete(db, "lint")
    assert claim_next(db) == "deploy"
    complete(db, "deploy")
    assert set(get_statuses(db).values()) == {Status.DONE}


def test_claim_with_no_plan_returns_none(db: sqlite3.Connection) -> None:
    assert claim_next(db) is None


@pytest.mark.parametrize("task_id", ["build", "unknown"])
def test_completing_unclaimed_task_fails(db: sqlite3.Connection, task_id: str) -> None:
    save_plan(db, RELEASE)
    with pytest.raises(TaskError, match=f"task is not claimed: {task_id}"):
        complete(db, task_id)


def test_completing_twice_fails(db: sqlite3.Connection) -> None:
    save_plan(db, RELEASE)
    task_id = claim_next(db)
    assert task_id is not None
    complete(db, task_id)
    with pytest.raises(TaskError):
        complete(db, task_id)


def test_competing_workers_never_get_the_same_task(tmp_path: Path) -> None:
    path = tmp_path / "tasks.db"
    save_plan(connect(path), [Task(f"t{n:03d}", 1, frozenset()) for n in range(200)])

    def worker() -> list[str]:
        connection = connect(path)  # each worker has its own connection
        claimed = []
        while (task_id := claim_next(connection)) is not None:
            claimed.append(task_id)
        return claimed

    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda _: worker(), range(8)))

    everything = [task_id for claimed in results for task_id in claimed]
    assert len(everything) == 200  # every task claimed ...
    assert len(set(everything)) == 200  # ... and none of them twice
