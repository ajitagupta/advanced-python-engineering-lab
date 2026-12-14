import heapq

from task_scheduler.models import Task


class PlanError(Exception):
    """The plan can't be scheduled."""


def check_plan(tasks: list[Task]) -> None:
    """Raise PlanError for duplicate IDs or unknown prerequisites."""
    seen: set[str] = set()

    for task in tasks:
        if task.task_id in seen:
            raise PlanError(f"duplicate task: {task.task_id}")
        seen.add(task.task_id)

    for task in tasks:
        for prerequisite in task.depends_on:
            if prerequisite not in seen:
                raise PlanError(
                    f"unknown prerequisite: {task.task_id} needs {prerequisite}"
                )


def schedule_sorted(tasks: list[Task]) -> list[str]:
    """Return task IDs so every task comes after its prerequisites."""
    check_plan(tasks)
    waiting: dict[str, int] = {task.task_id: len(task.depends_on) for task in tasks}
    priority: dict[str, int] = {task.task_id: task.priority for task in tasks}
    dependents: dict[str, list[str]] = {task.task_id: [] for task in tasks}

    ready = [task_id for task_id, count in waiting.items() if count == 0]
    order: list[str] = []

    for task in tasks:
        for prerequisite in task.depends_on:
            dependents[prerequisite].append(task.task_id)

    while ready:
        ready.sort(key=lambda task_id: (priority[task_id], task_id))
        current = ready.pop(0)
        order.append(current)
        for dependent in dependents[current]:
            waiting[dependent] -= 1
            if waiting[dependent] == 0:
                ready.append(dependent)

    if len(order) < len(tasks):
        raise PlanError("plan has a cycle")
    return order


def schedule_heap(tasks: list[Task]) -> list[str]:
    """Same order as schedule_sorted, but picks the next task with a heap."""
    check_plan(tasks)
    waiting: dict[str, int] = {task.task_id: len(task.depends_on) for task in tasks}
    priority: dict[str, int] = {task.task_id: task.priority for task in tasks}
    dependents: dict[str, list[str]] = {task.task_id: [] for task in tasks}

    ready = [
        (priority[task_id], task_id) for task_id, count in waiting.items() if count == 0
    ]
    heapq.heapify(ready)  # arrange the list as a heap, once
    order: list[str] = []

    for task in tasks:
        for prerequisite in task.depends_on:
            dependents[prerequisite].append(task.task_id)

    while ready:
        _, current = heapq.heappop(ready)
        order.append(current)
        for dependent in dependents[current]:
            waiting[dependent] -= 1
            if waiting[dependent] == 0:
                heapq.heappush(ready, (priority[dependent], dependent))

    if len(order) < len(tasks):
        raise PlanError("plan has a cycle")
    return order
