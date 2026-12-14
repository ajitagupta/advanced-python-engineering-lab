"""Store one plan and its task statuses in SQLite."""

import sqlite3
from pathlib import Path

from task_scheduler.graph import PlanError, schedule_sorted
from task_scheduler.models import Status, Task


class TaskError(Exception):
    """A claim or completion is not allowed."""


class PlanExistsError(PlanError):
    """A plan is already saved; only one plan per database."""


SCHEMA = """
CREATE TABLE IF NOT EXISTS tasks (
    task_id  TEXT PRIMARY KEY,
    priority INTEGER NOT NULL,
    status   TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS prerequisites (
    task_id      TEXT NOT NULL REFERENCES tasks (task_id),
    prerequisite TEXT NOT NULL REFERENCES tasks (task_id),
    PRIMARY KEY (task_id, prerequisite)
);
"""

# The pending task with the best priority whose prerequisites are all done.
# Ties: alphabetical by task_id, the same rule as schedule_sorted.
NEXT_READY = """
SELECT t.task_id
FROM tasks AS t
WHERE t.status = 'pending'
  AND NOT EXISTS (
      SELECT 1
      FROM prerequisites AS p
      JOIN tasks AS earlier ON earlier.task_id = p.prerequisite
      WHERE p.task_id = t.task_id AND earlier.status != 'done'
  )
ORDER BY t.priority, t.task_id
LIMIT 1
"""


def connect(path: str | Path) -> sqlite3.Connection:
    """Open the database and create the tables if needed.

    isolation_level=None means every statement is saved on its own straight
    away, unless we start a transaction ourselves with BEGIN.
    """
    connection = sqlite3.connect(path, timeout=5, isolation_level=None)
    connection.executescript(SCHEMA)
    return connection


def save_plan(connection: sqlite3.Connection, tasks: list[Task]) -> list[str]:
    """Save a new plan with every task pending and return its order.

    Raises PlanError if the plan is invalid or a plan already exists.
    """
    order = schedule_sorted(tasks)  # raises PlanError: duplicates, typos, cycles

    # BEGIN IMMEDIATE locks the database for writing until COMMIT, so two
    # callers can't both see "no plan yet" and both save one.
    connection.execute("BEGIN IMMEDIATE")
    try:
        (count,) = connection.execute("SELECT COUNT(*) FROM tasks").fetchone()
        if count > 0:
            raise PlanExistsError("a plan already exists")
        connection.executemany(
            "INSERT INTO tasks (task_id, priority, status) VALUES (?, ?, ?)",
            [(t.task_id, t.priority, Status.PENDING.value) for t in tasks],
        )
        connection.executemany(
            "INSERT INTO prerequisites (task_id, prerequisite) VALUES (?, ?)",
            [(t.task_id, p) for t in tasks for p in sorted(t.depends_on)],
        )
    except BaseException:
        connection.execute("ROLLBACK")
        raise
    connection.execute("COMMIT")
    return order


def get_statuses(connection: sqlite3.Connection) -> dict[str, Status]:
    """Return the status of every task, sorted by task ID."""
    rows = connection.execute("SELECT task_id, status FROM tasks ORDER BY task_id")
    return {task_id: Status(status) for task_id, status in rows}


def claim_next(connection: sqlite3.Connection) -> str | None:
    """Mark the next ready task as claimed and return its ID.

    Return None if no task is ready right now.
    """
    while True:
        row = connection.execute(NEXT_READY).fetchone()
        if row is None:
            return None
        task_id: str = row[0]

        # The WHERE checks the status again, inside the same statement.
        # If another worker claimed this task since our SELECT, 0 rows change.
        cursor = connection.execute(
            "UPDATE tasks SET status = ? WHERE task_id = ? AND status = ?",
            (Status.CLAIMED.value, task_id, Status.PENDING.value),
        )
        if cursor.rowcount == 1:
            return task_id
        # Someone else was faster: look for the next ready task.


def complete(connection: sqlite3.Connection, task_id: str) -> None:
    """Mark a claimed task as done.

    Raises TaskError if the task doesn't exist or isn't claimed.
    """
    cursor = connection.execute(
        "UPDATE tasks SET status = ? WHERE task_id = ? AND status = ?",
        (Status.DONE.value, task_id, Status.CLAIMED.value),
    )
    if cursor.rowcount == 0:
        raise TaskError(f"task is not claimed: {task_id}")
