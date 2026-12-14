"""Compare schedule_sorted and schedule_heap on plans of different shapes.

Run from the repo root:
    uv run python projects/04-task-scheduler/benchmarks/run_scheduler_benchmark.py

Three shapes of plan, from narrow to wide:
- chain: each task waits for the one before it, so only 1 task is ever ready
- mixed: each task waits for 0 to 3 random earlier tasks
- wide:  no task waits for another, so every task is ready at once
"""

import time
from collections.abc import Callable

from task_scheduler.graph import schedule_heap, schedule_sorted
from task_scheduler.models import Task
from task_scheduler.samples import make_plan

Schedule = Callable[[list[Task]], list[str]]
SIZES = [1_000, 2_000, 5_000]
REPEATS = 3


def make_chain(count: int) -> list[Task]:
    tasks = [Task("t00000", 1, frozenset())]
    for number in range(1, count):
        tasks.append(Task(f"t{number:05d}", 1, frozenset({f"t{number - 1:05d}"})))
    return tasks


SHAPES: dict[str, Callable[[int], list[Task]]] = {
    "chain": make_chain,
    "mixed": lambda size: make_plan(size, max_prerequisites=3, seed=42),
    "wide": lambda size: make_plan(size, max_prerequisites=0, seed=42),
}


def best_time(schedule: Schedule, tasks: list[Task]) -> float:
    """Fastest of a few runs, in seconds: less affected by other programs."""
    times = []
    for _ in range(REPEATS):
        start = time.perf_counter()
        schedule(tasks)
        times.append(time.perf_counter() - start)
    return min(times)


def most_ready_at_once(tasks: list[Task]) -> int:
    """How long the ready list gets at its longest, to show how wide a plan is."""
    waiting = {t.task_id: len(t.depends_on) for t in tasks}
    dependents: dict[str, list[str]] = {t.task_id: [] for t in tasks}
    for t in tasks:
        for p in t.depends_on:
            dependents[p].append(t.task_id)
    ready = [t for t, n in waiting.items() if n == 0]
    longest = len(ready)
    while ready:
        current = ready.pop()
        for d in dependents[current]:
            waiting[d] -= 1
            if waiting[d] == 0:
                ready.append(d)
        longest = max(longest, len(ready))
    return longest


def main() -> None:
    print("Time in seconds, best of 3 runs. 'max ready': most tasks ready at once.")
    header = f"{'shape':<8}{'tasks':>7}{'max ready':>11}"
    print(f"{header}{'sorted (s)':>12}{'heap (s)':>10}")
    for shape, make in SHAPES.items():
        for size in SIZES:
            tasks = make(size)
            assert schedule_sorted(tasks) == schedule_heap(tasks)  # same result
            sorted_s = best_time(schedule_sorted, tasks)
            heap_s = best_time(schedule_heap, tasks)
            print(
                f"{shape:<8}{size:>7}{most_ready_at_once(tasks):>11}"
                f"{sorted_s:>12.3f}{heap_s:>10.3f}"
            )


if __name__ == "__main__":
    main()
