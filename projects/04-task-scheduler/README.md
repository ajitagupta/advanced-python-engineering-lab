<p align="center">
  <img src="../../images/m04-task-scheduler.svg" width="120" alt="M04 logo">
</p>

# M04: Task Scheduling API

`graphs` · `heapq` · `SQLite` · `FastAPI` · `Pydantic`

[← Lab overview](../../README.md)

## Problem

**Problem:** Some tasks can only start after others are finished. For a software release, `test` needs `build`, and `deploy` needs `test` and `lint`. Someone has to work out which tasks can start now, and which of them is the most urgent. If several workers ask for work at the same moment, two of them can end up doing the same task.

**User:** Someone running small jobs that must happen in a fixed order, such as the steps of a release.

**Outcome:** A small web service. It checks and stores a plan of tasks, and whenever a worker asks, it hands out the most urgent task that is ready to start. Two workers never get the same task.

A **worker** is any program, or person, that does the actual work: it asks the service for a task, does it, and reports back when it's done. The service itself doesn't run any tasks. It only keeps track of them.

## Why a web API?

The earlier projects (M01–M03) are command-line tools for one person. You start them, they read a file, write a result and finish.

This project needs something different:

- **Several workers use it at the same time.** The service has to sit in the middle and answer everyone's "what should I do next?", so that two workers never get the same task.
- **It has to keep running.** A plan lasts until every task is done. Workers come and go during that time and ask again and again.

A command-line tool can't do either: it ends after one run, and other programs can't ask it anything. A **web API** is a program that keeps running and answers requests sent over HTTP, the same way a browser asks a website for a page.

It could work without an API: every worker could open the database file and call the Python functions directly. But then every worker would need this code, the database file and its rules. With an API, a worker only sends a web request. It doesn't need to know about SQLite, and could even be written in another language.

## Scope

**Core features**

- Check a plan: no duplicate task IDs, no prerequisites that don't exist, and no **cycles**. A cycle is a loop, such as `a` waiting for `b` while `b` waits for `a`: neither can ever start.
- Work out the order: every task after its prerequisites; among the tasks that are ready, priority 1 first; ties alphabetical.
- Store the plan and each task's status in SQLite, a database that lives in a single file.
- **Claim** the next ready task: the worker gets it, and it's marked as taken so nobody else gets it too.
- **Complete** a claimed task, which can make the tasks waiting for it ready.
- Offer all of this as a web API built with FastAPI, with request checks by Pydantic.

**Out of scope**

- Failed tasks and retries: a worker can only report "done".
- Workers that crash after claiming a task: their task stays claimed.
- More than one plan per database, user accounts, a user interface.
- Workers on several machines, or a database server instead of SQLite.

## Design

```mermaid
flowchart LR
    worker[(Worker or browser)]:::data <-->|HTTP| api[FastAPI routes]:::input
    api --> shape[Pydantic:<br/>shape of request]:::check
    shape --> repo[Repository:<br/>save, claim, complete]:::output
    repo --> plan[check_plan:<br/>duplicates, typos]:::check
    plan --> sched[Scheduler:<br/>order, cycles, priority]:::core
    repo <--> db[(tasks.db<br/>SQLite)]:::data

    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

| File | Job |
| :--- | :--- |
| `graph.py` | The rules: check a plan, find a valid order, apply priority. No file access. |
| `repository.py` | The memory: save the plan, claim tasks, mark them as done. The only file that touches the database. |
| `api.py` | The door: turns web requests into calls to `repository.py`. |

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| Example: a software release | A training plan | Easy to picture: build, lint, test, deploy |
| Priority 1 is the most urgent | A higher number is more urgent | Matches how "priority 1" is used in everyday language |
| A prerequisite always comes first, whatever the priority | Urgent tasks may skip ahead | A task can't run before what it needs; priority only decides among ready tasks |
| Ties are broken alphabetically by task ID | The task added first | The same plan always gives the same order, whatever order it was sent in |
| An invalid plan is rejected as a whole | Keep only the valid tasks | A half-accepted plan is confusing and hard to fix |
| One plan per database; a second plan is rejected | Replace the old plan | Replacing could throw away tasks a worker is busy with |
| Workers can only report "done" | Also report "failed", with retries | Keeps the project small |
| A task is taken only if it is still free, checked in the same step | First check which task is free, then take it | Two workers can never get the same task |
| No ready task: the answer is `{"task_id": null}` | An error | "Nothing to do right now" is normal, not a mistake |
| Plan and statuses are kept in a database | Keep them in memory, or in a JSON file | In memory, everything is lost when the service stops. A JSON file can't safely be changed by several workers at once; a database can, and it can check "still free" and take a task in one step |
| SQLite as the database | A database server such as PostgreSQL | SQLite is a single file and comes with Python: nothing to install or run. Enough for one machine |
| A web API | A command-line tool | Several workers need to ask the same running service; see [Why a web API?](#why-a-web-api) |

## Experiment

**Question:** Is it worth using a heap instead of sorting the list of ready tasks again every time? A heap (Python's `heapq`) keeps the smallest item at the front, so taking it out or adding one only moves a few items.

**Method:** Both versions (`schedule_sorted` and `schedule_heap`) run on the same plans and must return exactly the same order. Three shapes of plan:

- **chain:** each task waits for the one before it, so only 1 task is ever ready
- **mixed:** each task waits for 0 to 3 random earlier tasks
- **wide:** no task waits for another, so all of them are ready at once

Random plans use a fixed seed, so every run uses the same plans. 1,000, 2,000 and 5,000 tasks; each time is the fastest of 3 runs. Python 3.14 on Windows. Script: [`benchmarks/run_scheduler_benchmark.py`](./benchmarks/run_scheduler_benchmark.py).

**Results:**

| Shape | Tasks | Most ready at once | Sorted (s) | Heap (s) |
| :--- | ---: | ---: | ---: | ---: |
| chain | 1,000 | 1 | 0.001 | 0.001 |
| chain | 2,000 | 1 | 0.001 | 0.001 |
| chain | 5,000 | 1 | 0.005 | 0.003 |
| mixed | 1,000 | 240 | 0.009 | 0.001 |
| mixed | 2,000 | 501 | 0.042 | 0.002 |
| mixed | 5,000 | 1,273 | 0.265 | 0.007 |
| wide | 1,000 | 1,000 | 0.045 | 0.001 |
| wide | 2,000 | 2,000 | 0.181 | 0.002 |
| wide | 5,000 | 5,000 | 1.286 | 0.005 |

**Conclusion:**

- **Chain:** only one task is ever ready, so there is nothing to sort, and both versions are equally fast.
- **Wide:** the sorted version slows down sharply. Twice the tasks take about four times as long. For every task it picks, it works through the whole ready list again: with 5,000 tasks, that is 5,000 picks from a list of up to 5,000 tasks, about 12 million steps. The heap stores tasks in levels, each level twice as big as the one above, so 5,000 tasks fit into 13 levels. A pick only moves one task through these levels: about 13 steps per pick, about 65,000 in total. At 5,000 tasks it is about 250× faster.
- **A real release** has a handful of tasks, so at most 2 or 3 are ready at once. Sorting 3 items takes a few microseconds, so the heap can't save anything noticeable. It only pays off when hundreds or thousands of tasks are ready at the same time, as in a large data pipeline.

## Real-world relevance

- **Build pipelines:** CI jobs that wait for each other, like `needs:` in GitHub Actions, form the same kind of dependency graph and run in a valid order.
- **Job queues:** whenever many workers take jobs from one shared list, claiming has to check and change in one step, as here.
- **Data pipelines:** data jobs that depend on each other; an invalid plan should be rejected before anything runs.
- **Not covered:** failed tasks and retries, a time limit for claimed tasks (so a crashed worker's task is handed out again), several plans, logging in, workers on several machines.

## Run

Start the API from the repository root:

```powershell
uv run uvicorn task_scheduler.api:app --reload
```

Open http://127.0.0.1:8000/docs. FastAPI builds this page automatically: click a route, then "Try it out" and "Execute" to send a request from the browser. On this page, you play the worker. The plan is stored in `tasks.db` in the folder the API was started from; delete the file to start again with an empty database. Stop the API with Ctrl+C.

| Request | What it does |
| :--- | :--- |
| `POST /plan` | Check and save a plan; returns the order it will run in |
| `GET /plan` | Show the status of every task |
| `POST /claim` | "Give me a task": claims the next ready task, or returns `null` if none is ready |
| `POST /tasks/{task_id}/complete` | "I've finished this task": marks a claimed task as done |

Example plan for `POST /plan`:

```json
{
  "tasks": [
    {"task_id": "build", "priority": 2},
    {"task_id": "lint", "priority": 1},
    {"task_id": "test", "priority": 1, "depends_on": ["build"]},
    {"task_id": "deploy", "priority": 1, "depends_on": ["test", "lint"]}
  ]
}
```

Answer:

```json
{"order": ["lint", "build", "test", "deploy"]}
```

Each task's status goes **pending → claimed → done**. `GET /plan` shows where every task stands. A short session with the plan above:

**1. Right after `POST /plan`:** every task is pending. `GET /plan`:

```json
{"tasks": {"build": "pending", "deploy": "pending", "lint": "pending", "test": "pending"}}
```

**2. Two workers ask for work.** `POST /claim` twice:

```json
{"task_id": "lint"}
{"task_id": "build"}
```

`lint` comes first because it has priority 1. `GET /plan` now shows both as claimed:

```json
{"tasks": {"build": "claimed", "deploy": "pending", "lint": "claimed", "test": "pending"}}
```

**3. A third worker asks.** `POST /claim`:

```json
{"task_id": null}
```

Nothing is ready: `test` waits for `build`, and `deploy` waits for `test` and `lint`.

**4. `build` is finished.** `POST /tasks/build/complete` returns the statuses:

```json
{"tasks": {"build": "done", "deploy": "pending", "lint": "claimed", "test": "pending"}}
```

`test` still shows pending, but it is now ready: the next `POST /claim` returns `{"task_id": "test"}`.

**5. Everything is finished.** After `test`, `lint` and `deploy` are completed, `GET /plan` shows:

```json
{"tasks": {"build": "done", "deploy": "done", "lint": "done", "test": "done"}}
```

Run the tests and the experiment:

```powershell
uv run pytest projects/04-task-scheduler
uv run python projects/04-task-scheduler/benchmarks/run_scheduler_benchmark.py
```

## Learning roadmap

### 1. Decisions and model

- [x] Decide the example, priority, ties and what happens to invalid plans. Write the `Task` model and `Status`.

### 2. Check a plan

- [x] Reject duplicates and unknown prerequisites. Find a valid order and detect cycles.

### 3. Priority

- [x] Pick ready tasks by priority, first by sorting a list, then with a heap.

### 4. Storage

- [x] Save the plan in SQLite. Claim and complete tasks, with only one winner per claim.

### 5. API

- [x] Offer plan, claim and complete as web requests with FastAPI and Pydantic.

### 6. Experiment and reflect

- [x] Compare the sorted list and the heap on plans of different shapes. Add sample output and results.

## Definition of done

- [x] Sample input and output show the intended result.
- [x] Every task comes after its prerequisites; cycles, duplicates and unknown prerequisites are rejected.
- [x] Ties are broken the same way every time.
- [x] Completing a task that isn't claimed fails.
- [x] Two workers can never claim the same task, checked by a test.
- [x] Ruff, mypy and pytest checks pass.
- [x] The experiment script and results are reproducible.
- [x] Key code paths can be explained without notes.
