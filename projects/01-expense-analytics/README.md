# M01: Expense Analytics Engine

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Product brief

**Problem:** Turn a transaction CSV into trustworthy monthly and category spending summaries without manual spreadsheet calculations.

**Target user:** A person who wants to understand spending and reconcile imported transactions.

**Outcome:** A CLI accepting a CSV and returning monthly/category totals, with explicit duplicates and invalid-row reporting.

**Scope:** One currency per report, deterministic rule-based categories, CSV input and JSON or terminal output. No banking integration, UI or ML.

## System design

CSV reader → validation and normalization → deduplication → categorization → aggregation → report formatter. Keep domain calculations independent of I/O.

Before implementation, sketch the component boundaries, input/output contracts and expected failure behavior. Record at least one alternative and why the selected design is appropriate.

## Learning roadmap

### 1. Discover and model

- [ ] Define the required report and CSV fields: transaction ID, date, amount, currency and description. Study identity, equality, aliasing, mutable defaults, dataclasses, enums and Decimal.

### 2. Build the baseline

- [ ] Read CSV, validate records and implement category/month summaries using straightforward loops. Establish how refunds, rounding and unknown categories are represented.

### 3. Improve data structures

- [ ] Use sets for duplicate IDs and dictionaries for indexed rules and aggregation. Separate parser, category policy and reporting interfaces. Add a typed CLI.

### 4. Verify and profile

- [ ] Test malformed records, empty input, duplicates, refunds and currency mismatches. Use generated fixtures to verify totals reconcile. Benchmark baseline and indexed aggregation; record complexity and results.

### 5. Reflect

- [ ] Show the input/output example, explain the chosen data structures, review trade-offs and document limitations.

## Engineering experiment

Compare repeated per-group scans with single-pass dictionary aggregation on fixed-seed datasets with 1,000, 10,000 and 100,000 rows. Compare identical results, timing and memory; vary group count separately.

Record the environment, workload, baseline, measurement method, repeated results and limitations. A negative result is valid if the comparison is fair.

## Definition of done

- [ ] Intended user outcome is demonstrated with sample input and output.
- [ ] Exact Decimal arithmetic; category and monthly totals reconcile; duplicate policy is deterministic; invalid rows are reported without silently changing totals.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] Benchmark script and results are reproducible.
- [ ] README includes actual run commands once implemented.
- [ ] Product decisions, architecture choices and trade-offs are documented.
- [ ] Key code paths can be explained independently.

## Reflection questions

- Why is Decimal preferable to float for monetary calculations?
- When are sets and dictionaries worth the additional memory?
- How would requirements change if multiple currencies were needed?

## Evidence of learning

Keep implementation, tests, examples, benchmarks and a concise decision log in this folder. Use AI-assisted development to investigate alternatives, not to bypass independent reasoning.
