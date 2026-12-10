<p align="center">
  <img src="logo.svg" width="120" alt="M04 logo">
</p>

# M04: Task Scheduling API

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Product brief

**Problem:** Select the next eligible task when priorities and prerequisites interact.

**Target user:** A developer orchestrating small jobs that must execute in dependency order.

**Outcome:** A FastAPI service returning a deterministic schedule and supporting atomic task claim and completion.

**Scope:** Single SQLite database, dependency DAG, priority and task status. No distributed workers, authentication service or UI.

## System design

```mermaid
flowchart LR
    client[(API client)]:::data <--> api[FastAPI routes]:::input
    api --> val[Pydantic validation]:::check
    val --> service[Application service]:::core
    service --> engine[Graph and priority engine]:::core
    service --> repo[SQLite repository]:::output
    repo <--> db[(SQLite)]:::data
    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

Keep scheduling logic pure; enforce atomic claims in persistence.

Before implementation, sketch the component boundaries, input/output contracts and expected failure behavior. Record at least one alternative and why the selected design is appropriate.

## Learning roadmap

### 1. Discover and define invariants

- [ ] Define task ID, priority, dependencies and status. Decide whether higher numbers mean higher priority, how ties break and what invalid graphs mean.

### 2. Implement graph baseline

- [ ] Represent adjacency and indegree; implement topological ordering and cycle detection, including missing prerequisites and disconnected graphs.

### 3. Add priority scheduling

- [ ] Construct a sorted ready-list baseline and a heap-based ready queue. Apply priority only among eligible nodes and use stable tie-breaking.

### 4. Expose the API

- [ ] Define create/validate plan, claim and complete operations. Use Pydantic validation and SQLite transactions; implement conditional claims so only one caller succeeds.

### 5. Verify and benchmark

- [ ] Test chains, diamonds, cycles, missing dependencies, deterministic ties and simultaneous claims. Compare repeated sorting with heap selection under reproducible DAG workloads.

### 6. Reflect

- [ ] Document transaction boundaries, errors, concurrency assumptions and what would change with distributed execution.

## Engineering experiment

Compare sorted ready-list vs heap-based selection on fixed-seed DAGs with different widths and task counts; ensure exactly identical scheduling semantics. Separately demonstrate competing claims.

Record the environment, workload, baseline, measurement method, repeated results and limitations. A negative result is valid if the comparison is fair.

## Definition of done

- [ ] Intended user outcome is demonstrated with sample input and output.
- [ ] All dependencies precede successors; cycles and unknown IDs are rejected; ties are deterministic; completing an unclaimed task fails; competing claims cannot both succeed.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] Benchmark script and results are reproducible.
- [ ] README includes actual run commands once implemented.
- [ ] Product decisions, architecture choices and trade-offs are documented.
- [ ] Key code paths can be explained independently.

## Reflection questions

- Why does priority not override a dependency?
- When is a heap a better choice than repeated sorting?
- Why is a read-then-write claim unsafe without atomicity?

## Evidence of learning

Keep implementation, tests, examples, benchmarks and a concise decision log in this folder. Use AI-assisted development to investigate alternatives, not to bypass independent reasoning.
