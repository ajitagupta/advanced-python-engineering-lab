<p align="center">
  <img src="logo.svg" width="120" alt="M01 logo">
</p>

# M01: Expense Analytics Engine

`dataclasses` · `enum` · `Decimal` · `sets and dicts` · `CLI`

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Problem

**Problem:** Bank and card exports are long CSV files. Getting monthly and category totals means manual work in a spreadsheet, and mistakes (duplicates, rounding, missed rows) are easy to miss.
**User:** A person who wants to understand their spending from a CSV export.
**Outcome:** A command that turns the CSV into monthly and category totals that add up exactly, and reports every row it could not use.

## Scope

**Core features**

- Read a CSV with transaction ID, date, amount, currency and description.
- Validate each row and report invalid rows with a reason.
- Detect duplicate transaction IDs.
- Assign categories with simple keyword rules.
- Show totals per month and per category, plus a separate refunds line.

**Out of scope**

- Banking connections, web interface, machine learning.
- More than one currency per report.
- Budgets, forecasts or charts.

## Design

```mermaid
flowchart LR
    csv[(transactions.csv)]:::data --> reader[CSV reader]:::input
    subgraph domain [Domain logic, no file access]
        val[Validator]:::check --> dedup[Deduplicator]:::check
        dedup --> cat[Categoriser]:::core
        cat --> agg[Aggregator]:::core
    end
    reader --> val
    rules[Category rules]:::input --> cat
    agg --> report[Report]:::output
    val -. invalid rows .-> report
    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    style domain fill:#FFFFFF,stroke:#9CA3AF,stroke-dasharray:4 4,color:#374151
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

The calculations work on `Transaction` objects only. They do not read files or print, so they can be tested without a CSV.

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| Amounts as `Decimal` | `float` | `float` cannot represent most cents exactly, and errors add up over many rows |
| Same ID and same data: count once and report. Same ID with different data: invalid | Always keep the first | An overlapping export is harmless, but conflicting data needs a person to look at it |
| Refunds (positive amounts) on a separate line | Subtract from their category | Spending per category stays visible, and refunds can be checked on their own |
| Unmatched transactions go to `Uncategorised` | Report as invalid | Totals stay complete, and missing rules are easy to spot |
| Keep the bank's signs (spending negative) | Show spending as positive | No conversion step, and the report matches the CSV |
| One currency per report; other currencies are invalid rows | Convert currencies | Conversion needs exchange rates and dates, which is a separate problem |
| Amounts with more than two decimal places are invalid rows; others are normalised to two places (`-89.0` → `-89.00`) | Round them to two places | Rounding would silently change an amount, and invalid rows must never change the totals |

## Experiment

**Question:** How much faster is a single pass with a dictionary than scanning all rows once per category, and how does that change with the number of categories?
**Method:** Generated datasets with a fixed seed, 1,000, 10,000 and 100,000 rows. Vary the number of categories separately. Check that both versions give identical totals. Repeat each run and record time and memory.
**Results:** To do.
**Conclusion:** To do.

## Run

```powershell
uv run expense-report transactions.csv
```

(Planned command.)

## Learning roadmap

### 1. Discover and model

- [x] Define the CSV fields and the report. Study identity, equality, aliasing, mutable defaults, dataclasses, enums and `Decimal`.

### 2. Build the baseline

- [x] Read the CSV, validate records and calculate category and month totals with simple loops.

### 3. Improve data structures

- [ ] Use sets for duplicate IDs and dictionaries for rules and totals. Separate parser, category rules and report. Add a typed CLI.

### 4. Verify and profile

- [ ] Test invalid rows, empty input, duplicates, refunds and other currencies. Check that totals reconcile on generated data. Run the experiment.

### 5. Reflect

- [ ] Add sample input and output, and fill in the experiment results.

## Definition of done

- [ ] Sample input and output show the intended result.
- [ ] All amounts use `Decimal`; month totals and category totals add up to the same overall total.
- [ ] Duplicates are handled as decided; invalid rows are reported and never change the totals silently.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] The experiment script and results are reproducible.
- [ ] Key code paths can be explained without notes.
