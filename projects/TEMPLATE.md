# Project template

## Start a new project

Run these from the repo root. If you run them from a project folder, `uv init` creates the new project inside that folder.

```powershell
uv init --lib --name <package> projects/NN-name
uv add <package>
uv add --package <package> <library>   # e.g. pypdf, only for this project
```

Run all checks from the repo root: `uv run ruff check`, `uv run ruff format --check`, `uv run mypy`, `uv run pytest`.

## README structure

````markdown
<p align="center">
  <img src="../../images/mNN-name.svg" width="120" alt="MNN logo">
</p>

# MNN: Project name

`topic` · `topic` · `topic`

[← Lab overview](../../README.md)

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

Components and how data flows between them. Keep the same colours in every project:

```mermaid
flowchart LR
    in[(Input file)]:::data --> reader[Reader]:::input
    reader --> val[Validator]:::check
    val --> logic[Core logic]:::core
    logic --> out[Report]:::output

    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| ... | ... | ... |

## Experiment

**Question:** What am I measuring, and why?

**Method:** Data, sizes, repetitions, environment.

**Results:** Table or chart.

**Conclusion:** What the results mean for the design.

## Real-world relevance

- **<Area>:** where a pattern from this project applies in practice.
- **Not covered:** what a real-world version would still need.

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
