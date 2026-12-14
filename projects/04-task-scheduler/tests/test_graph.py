import pytest
from task_scheduler.graph import PlanError, check_plan, topological_order
from task_scheduler.models import Task


def task(task_id: str, *depends_on: str, priority: int = 1) -> Task:
    return Task(task_id, priority, frozenset(depends_on))


RELEASE = [
    task("deploy", "test", "lint"),
    task("test", "build"),
    task("lint"),
    task("build"),
]


def test_release_order() -> None:
    assert topological_order(RELEASE) == ["build", "lint", "test", "deploy"]


def test_input_order_does_not_matter() -> None:
    assert topological_order(list(reversed(RELEASE))) == topological_order(RELEASE)


def test_chain() -> None:
    tasks = [task("c", "b"), task("b", "a"), task("a")]
    assert topological_order(tasks) == ["a", "b", "c"]


def test_diamond() -> None:
    tasks = [task("d", "b", "c"), task("c", "a"), task("b", "a"), task("a")]
    assert topological_order(tasks) == ["a", "b", "c", "d"]


def test_ties_are_alphabetical() -> None:
    tasks = [task("zip"), task("audit"), task("merge")]
    assert topological_order(tasks) == ["audit", "merge", "zip"]


def test_empty_plan() -> None:
    assert topological_order([]) == []


def test_cycle_is_rejected() -> None:
    with pytest.raises(PlanError, match="cycle"):
        topological_order([task("a", "b"), task("b", "a")])


def test_task_depending_on_itself_is_a_cycle() -> None:
    with pytest.raises(PlanError, match="cycle"):
        topological_order([task("a", "a")])


def test_cycle_behind_valid_tasks_is_rejected() -> None:
    tasks = [task("build"), task("test", "build", "deploy"), task("deploy", "test")]
    with pytest.raises(PlanError, match="cycle"):
        topological_order(tasks)


def test_duplicate_id_is_rejected() -> None:
    with pytest.raises(PlanError, match="duplicate task: build"):
        check_plan([task("build"), task("build", priority=2)])


def test_unknown_prerequisite_is_rejected() -> None:
    with pytest.raises(PlanError, match="unknown prerequisite: deploy needs tset"):
        check_plan([task("deploy", "tset")])


def test_prerequisite_listed_later_is_fine() -> None:
    check_plan([task("test", "build"), task("build")])
