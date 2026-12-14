"""Web API for the task scheduler.

Run it with:  uv run uvicorn task_scheduler.api:app --reload
Then open http://127.0.0.1:8000/docs to try every route in the browser.
"""

import sqlite3
from collections.abc import Iterator
from pathlib import Path
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from task_scheduler.graph import PlanError
from task_scheduler.models import Task
from task_scheduler.repository import (
    PlanExistsError,
    TaskError,
    claim_next,
    complete,
    connect,
    get_statuses,
    save_plan,
)

# --- What the API accepts and returns (Pydantic checks these for us) ---


class TaskIn(BaseModel):
    task_id: str = Field(min_length=1)
    priority: int = Field(ge=1)  # 1 is the highest priority
    depends_on: list[str] = []


class PlanIn(BaseModel):
    tasks: list[TaskIn]


class OrderOut(BaseModel):
    order: list[str]


class StatusesOut(BaseModel):
    tasks: dict[str, str]


class ClaimOut(BaseModel):
    task_id: str | None  # None: nothing is ready right now


# --- One database connection per request ---


def get_db(request: Request) -> Iterator[sqlite3.Connection]:
    connection = connect(request.app.state.db_path)
    try:
        yield connection
    finally:
        connection.close()


Db = Annotated[sqlite3.Connection, Depends(get_db)]


# --- Routes ---


def create_app(db_path: Path) -> FastAPI:
    app = FastAPI(title="Task scheduler")
    app.state.db_path = db_path

    @app.post("/plan", status_code=201)
    def create_plan(plan: PlanIn, db: Db) -> OrderOut:
        """Save a plan and return the order it will run in."""
        tasks = [
            Task(t.task_id, t.priority, frozenset(t.depends_on)) for t in plan.tasks
        ]
        try:
            order = save_plan(db, tasks)
        except PlanExistsError as error:
            raise HTTPException(status_code=409, detail=str(error)) from error
        except PlanError as error:
            raise HTTPException(status_code=422, detail=str(error)) from error
        return OrderOut(order=order)

    @app.get("/plan")
    def show_plan(db: Db) -> StatusesOut:
        """Show the status of every task."""
        statuses = get_statuses(db)
        return StatusesOut(tasks={t: s.value for t, s in statuses.items()})

    @app.post("/claim")
    def claim(db: Db) -> ClaimOut:
        """Give the caller the next ready task and mark it as claimed."""
        return ClaimOut(task_id=claim_next(db))

    @app.post("/tasks/{task_id}/complete")
    def complete_task(task_id: str, db: Db) -> StatusesOut:
        """Mark a claimed task as done."""
        try:
            complete(db, task_id)
        except TaskError as error:
            raise HTTPException(status_code=409, detail=str(error)) from error
        return show_plan(db)

    return app


app = create_app(Path("tasks.db"))
