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
| Same ID and same data: count once and report. Same ID with different data: conflict, both rows left out and reported | Keep the first row | It is unknown which amount is right, and a wrong amount must not enter the totals silently |
| Refunds (positive amounts) on a separate line | Subtract from their category | Spending per category stays visible, and refunds can be checked on their own |
| Unmatched transactions go to `Uncategorised` | Report as invalid | Totals stay complete, and missing rules are easy to spot |
| Keep the bank's signs (spending negative) | Show spending as positive | No conversion step, and the report matches the CSV |
| One currency per report; other currencies are invalid rows | Convert currencies | Conversion needs exchange rates and dates, which is a separate problem |
| Category rules in a CSV file (`keyword,category`); the first matching keyword wins | Keywords in the code | Rules can change without code changes, and an unknown category fails when the file is loaded |
| Amounts with more than two decimal places are invalid rows; others are normalised to two places (`-89.0` → `-89.00`) | Round them to two places | Rounding would silently change an amount, and invalid rows must never change the totals |

## Experiment

**Question:** How much faster is one pass with a dictionary than scanning all rows once per group, and how does that change with the number of groups?

**The two versions:** both give the same month totals. They differ in how the dictionary is used while going through the rows.

- **Scan** (`totals_by_month`): for each month, read all rows again and add up the ones from that month. The dictionary is only filled at the end, one month at a time.
- **Single pass** (`totals_by_month_single_pass`): the dictionary holds a running total per month from the start. Each row goes straight to its month's entry, so every row is read once.

**Method:** Generated transactions with a fixed seed: 1,000, 10,000 and 100,000 rows, spread over 1, 12 and 120 months. Months are used as groups because the categories are a fixed set of five. Both versions must give identical totals. Median of 3 runs, measured with Python 3.14 on Linux. Script: [`benchmarks/run_benchmark.py`](./benchmarks/run_benchmark.py).

**Results:**

| Rows | Months | Scan (ms) | Single pass (ms) | Speed-up |
| ---: | ---: | ---: | ---: | ---: |
| 1,000 | 1 | 1.1 | 0.7 | 1.6x |
| 1,000 | 12 | 6.9 | 0.7 | 10.3x |
| 1,000 | 120 | 60.5 | 0.7 | 88.6x |
| 10,000 | 1 | 11.7 | 7.1 | 1.7x |
| 10,000 | 12 | 54.2 | 4.5 | 11.9x |
| 10,000 | 120 | 554.2 | 5.8 | 96.0x |
| 100,000 | 1 | 102.6 | 52.2 | 2.0x |
| 100,000 | 12 | 451.1 | 43.9 | 10.3x |
| 100,000 | 120 | 4,351.8 | 45.0 | 96.8x |

**Conclusion:**

- Scan time grows with rows × months. Single-pass time grows only with rows.
- With 1 month, both are similar. With 120 months, the single pass is about 100× faster.
- The tool uses the single pass.

## Real-world relevance

- **Data imports:** many projects start by importing exports from other systems. Rejected rows are reported with line number and ID, so problems can be traced back to the source.
- **Money:** amounts use `Decimal` and are never rounded silently, as accounting and invoicing data requires.
- **Repeated imports:** identical rows are counted once and conflicting rows are flagged, so overlapping exports do not change the totals.
- **Performance:** loops that read all rows once per group are a common cause of slow code. The experiment shows when this starts to matter.
- **Not covered:** semicolon-separated or Latin-1 files, several currencies, databases.

## Run

From the repository root:

```powershell
uv run expense-report projects/01-expense-analytics/examples/transactions.csv --rules projects/01-expense-analytics/examples/rules.csv
```

Output for the [example transactions](./examples/transactions.csv) and [rules](./examples/rules.csv):

```text
Expense report (CHF)

By month
  2027-01            -229.60
  2027-02             -32.40

By category
  Groceries           -78.00
  Transport           -89.00
  Shopping           -120.00
  Uncategorised         0.00
  Refunds              25.00

  Total              -262.00

Skipped duplicates: T002
Conflicting IDs (left out): none
Invalid rows: 1
  line 7 (T005): amount "abc" is not a number
```

Run the experiment:

```powershell
uv run python projects/01-expense-analytics/benchmarks/run_benchmark.py
```

## Learning roadmap

### 1. Discover and model

- [x] Define the CSV fields and the report. Study identity, equality, aliasing, mutable defaults, dataclasses, enums and `Decimal`.

### 2. Build the baseline

- [x] Read the CSV, validate records and calculate category and month totals with simple loops.

### 3. Improve data structures

- [x] Use sets for duplicate IDs and dictionaries for rules and totals. Separate parser, category rules and report. Add a typed CLI.

### 4. Verify and profile

- [x] Test invalid rows, empty input, duplicates, refunds and other currencies. Check that totals reconcile on generated data. Run the experiment.

### 5. Reflect

- [x] Add sample input and output, and fill in the experiment results.

## Definition of done

- [x] Sample input and output show the intended result.
- [x] All amounts use `Decimal`; month totals and category totals add up to the same overall total.
- [x] Duplicates are handled as decided; invalid rows are reported and never change the totals silently.
- [x] Ruff, mypy and pytest checks pass.
- [x] The experiment script and results are reproducible.
- [x] Key code paths can be explained without notes.
