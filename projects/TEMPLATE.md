# Project template

## Start a new project

```powershell
uv init --lib --name <package> projects/NN-name
uv add <package>
uv add --package <package> <library>   # e.g. pypdf, only for this project
```

Run all checks from the repo root: `uv run ruff check`, `uv run ruff format --check`, `uv run mypy`, `uv run pytest`.

## README structure

````markdown
# MNN: Project name

`topic` · `topic` · `topic`

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Problem

**Problem:** What is hard or slow today?
**User:** Who has this problem?
**Outcome:** What can they do with this tool?

## Scope

**Core features**

- ...

**Out of scope**

- ...

## Design

Components and how data flows between them, e.g. `reader → validator → aggregator → report`.

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| ... | ... | ... |

## Experiment

**Question:** What am I measuring, and why?
**Method:** Data, sizes, repetitions, environment.
**Results:** Table or chart.
**Conclusion:** What the results mean for the design.

## Run

```powershell
uv run ...
```

## Learning roadmap

- [ ] Steps while the project is in progress.

## Definition of done

- [ ] ...
````

Fill in Problem, Scope and Design before writing code. Fill in Decisions, Experiment and Run as the project progresses.
