"""Random plans for tests and the benchmark."""

import random

from task_scheduler.models import Task


def make_plan(count: int, max_prerequisites: int = 3, seed: int = 42) -> list[Task]:
    """Make a plan without cycles: each task only depends on tasks made before it.

    The same seed always gives the same plan. The list is shuffled, so the
    order of the list says nothing about the order of the tasks.
    """
    rng = random.Random(seed)
    tasks: list[Task] = []
    for number in range(count):
        earlier = [task.task_id for task in tasks]
        how_many = rng.randint(0, min(max_prerequisites, len(earlier)))
        depends_on = frozenset(rng.sample(earlier, how_many))
        tasks.append(Task(f"t{number:05d}", rng.randint(1, 5), depends_on))
    rng.shuffle(tasks)
    return tasks
