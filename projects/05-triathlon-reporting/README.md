<p align="center">
  <img src="logo.svg" width="120" alt="M05 logo">
</p>

# M05: Triathlon Reporting Engine

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Product brief

**Problem:** Automatically convert swimming, cycling and running logs into a useful weekly training overview.

**Target user:** A recreational triathlete who wants to review training consistency and performance without manually compiling spreadsheets.

**Outcome:** A CLI producing a reproducible HTML report with discipline totals, pace/speed and historical comparisons.

**Scope:** Sample or compatible personal CSV exports; deterministic descriptive metrics only. No predictive coaching, ML, external accounts or elaborate dashboard. Keep real data private.

## System design

```mermaid
flowchart LR
    csv[(Workout CSV exports)]:::data --> adapters[Input adapters]:::input
    adapters --> norm[Validate and normalise]:::check
    norm --> metrics[Metric calculators]:::core
    metrics --> model[Report model]:::core
    model --> render[HTML renderer<br/>Jinja2]:::output
    render --> html[(report.html)]:::data
    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

Keep calculations independent of presentation.

Before implementation, sketch the component boundaries, input/output contracts and expected failure behavior. Record at least one alternative and why the selected design is appropriate.

## Learning roadmap

### 1. Discover and define the report

- [ ] Identify questions an athlete wants answered: sessions, distance, duration and comparable performance trends. Define sport, timestamp, distance, duration and optional workout type; choose consistent units and week boundaries.

### 2. Validate and normalize

- [ ] Build a CSV adapter, reject impossible or missing mandatory values, normalize meters/seconds and dates, define duplicate and missing-data behavior. Add small synthetic fixtures.

### 3. Calculate metrics

- [ ] Implement discipline totals and weighted pace/speed from total distance and duration. Distinguish missing data from zero, avoid comparing incompatible workouts and add previous-week comparisons.

### 4. Design extensions

- [ ] Separate input, metrics and renderer interfaces; add a second simple fixture adapter or metric to demonstrate extensibility without changing unrelated code.

### 5. Render and automate

- [ ] Generate charts and a static HTML report with a documented CLI. Support deterministic weekly runs; make PDF output optional.

### 6. Verify and consolidate

- [ ] Compare batch and incremental aggregation using identical records. Test week boundaries, duplicates, missing records, unit conversion and hand-calculated metrics; document limitations and privacy decisions.

## Engineering experiment

Compare batch aggregation with incremental accumulation on reproducible workout fixtures. Verify equal results within declared numerical tolerance; measure time and memory. Demonstrate adding a new metric through the existing interface.

Record the environment, workload, baseline, measurement method, repeated results and limitations. A negative result is valid if the comparison is fair.

## Definition of done

- [ ] Intended user outcome is demonstrated with sample input and output.
- [ ] Hand-calculated totals match; weighted pace/speed is correct; empty disciplines show no data; invalid records are reported; reports are reproducible and sample data is synthetic.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] Benchmark script and results are reproducible.
- [ ] README includes actual run commands once implemented.
- [ ] Product decisions, architecture choices and trade-offs are documented.
- [ ] Key code paths can be explained independently.

## Reflection questions

- Why is averaging individual paces often misleading?
- Which data should be normalized at ingestion rather than rendering?
- What is the simplest extension mechanism that meets the requirements?

## Evidence of learning

Keep implementation, tests, examples, benchmarks and a concise decision log in this folder. Use AI-assisted development to investigate alternatives, not to bypass independent reasoning.
