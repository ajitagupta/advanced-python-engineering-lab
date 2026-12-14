from collections.abc import Callable

import pytest
from task_scheduler.graph import PlanError, check_plan, schedule_heap, schedule_sorted
from task_scheduler.models import Task
from task_scheduler.samples import make_plan

Schedule = Callable[[list[Task]], list[str]]
BOTH = pytest.mark.parametrize("schedule", [schedule_sorted, schedule_heap])


def task(task_id: str, *depends_on: str, priority: int = 1) -> Task:
    return Task(task_id, priority, frozenset(depends_on))


RELEASE = [
    task("deploy", "test", "lint"),
    task("test", "build"),
    task("lint"),
    task("build"),
]


@BOTH
def test_release_order(schedule: Schedule) -> None:
    assert schedule(RELEASE) == ["build", "lint", "test", "deploy"]


@BOTH
def test_input_order_does_not_matter(schedule: Schedule) -> None:
    assert schedule(list(reversed(RELEASE))) == schedule(RELEASE)


@BOTH
def test_chain(schedule: Schedule) -> None:
    tasks = [task("c", "b"), task("b", "a"), task("a")]
    assert schedule(tasks) == ["a", "b", "c"]


@BOTH
def test_diamond(schedule: Schedule) -> None:
    tasks = [task("d", "b", "c"), task("c", "a"), task("b", "a"), task("a")]
    assert schedule(tasks) == ["a", "b", "c", "d"]


@BOTH
def test_ties_are_alphabetical(schedule: Schedule) -> None:
    tasks = [task("zip"), task("audit"), task("merge")]
    assert schedule(tasks) == ["audit", "merge", "zip"]


@BOTH
def test_priority_1_goes_first(schedule: Schedule) -> None:
    tasks = [task("audit", priority=3), task("zip", priority=1)]
    assert schedule(tasks) == ["zip", "audit"]


@BOTH
def test_dependency_beats_priority(schedule: Schedule) -> None:
    tasks = [
        task("build", priority=2),
        task("lint", priority=1),
        task("test", "build", priority=1),
        task("deploy", "test", "lint", priority=1),
    ]
    assert schedule(tasks) == ["lint", "build", "test", "deploy"]


@BOTH
def test_empty_plan(schedule: Schedule) -> None:
    assert schedule([]) == []


@BOTH
def test_cycle_is_rejected(schedule: Schedule) -> None:
    with pytest.raises(PlanError, match="cycle"):
        schedule([task("a", "b"), task("b", "a")])


@BOTH
def test_task_depending_on_itself_is_a_cycle(schedule: Schedule) -> None:
    with pytest.raises(PlanError, match="cycle"):
        schedule([task("a", "a")])


@BOTH
def test_cycle_behind_valid_tasks_is_rejected(schedule: Schedule) -> None:
    tasks = [task("build"), task("test", "build", "deploy"), task("deploy", "test")]
    with pytest.raises(PlanError, match="cycle"):
        schedule(tasks)


@BOTH
def test_every_task_comes_after_its_prerequisites(schedule: Schedule) -> None:
    tasks = make_plan(500)
    position = {task_id: index for index, task_id in enumerate(schedule(tasks))}
    assert len(position) == len(tasks)
    for t in tasks:
        for prerequisite in t.depends_on:
            assert position[prerequisite] < position[t.task_id]


@pytest.mark.parametrize("seed", [1, 2, 3, 4, 5])
def test_sorted_and_heap_give_the_same_order(seed: int) -> None:
    tasks = make_plan(300, seed=seed)
    assert schedule_sorted(tasks) == schedule_heap(tasks)


def test_same_seed_gives_same_plan() -> None:
    assert make_plan(50, seed=7) == make_plan(50, seed=7)


def test_duplicate_id_is_rejected() -> None:
    with pytest.raises(PlanError, match="duplicate task: build"):
        check_plan([task("build"), task("build", priority=2)])


def test_unknown_prerequisite_is_rejected() -> None:
    with pytest.raises(PlanError, match="unknown prerequisite: deploy needs tset"):
        check_plan([task("deploy", "tset")])


def test_prerequisite_listed_later_is_fine() -> None:
    check_plan([task("test", "build"), task("build")])
