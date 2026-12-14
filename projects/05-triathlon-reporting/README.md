<p align="center">
  <img src="../../images/m05-triathlon-reporting.svg" width="120" alt="M05 logo">
</p>

# M05: Triathlon Reporting Engine

`datetime` · `Jinja2` · `weighted averages` · `several input formats`

[← Lab overview](../../README.md)

## Problem

**Problem:** Training logs list single sessions. To see how a week went, you have to add up distance and time per sport by hand, and work out average pace correctly: averaging the pace of each session gives the wrong answer.
**User:** A recreational triathlete who logs swim, bike and run sessions and wants a weekly overview without a spreadsheet.
**Outcome:** A command that reads a training log and writes a weekly HTML report: sessions, distance, time and average pace or speed per sport, compared with the week before.

## Scope

**Core features**

- Read a training log in our own CSV format, or in a sports app's export format.
- Skip and list rows that can't be used; count repeated rows once.
- Add up sessions, distance and time per sport for one week (Monday to Sunday).
- Work out average pace from the week's totals: swim in min/100 m, bike in km/h, run in min/km.
- Compare each sport's distance with the previous week.
- Write the report as an HTML page, using a Jinja2 template.

**Out of scope**

- Charts, PDF output, heart rate, elevation or training load.
- Connecting to a sports app's account: the export file is read instead.
- Reports over several weeks or months.
- Real personal data: the example files are made up.

## Design

```mermaid
flowchart LR
    csv[(Training log<br/>CSV)]:::data --> reader[Reader:<br/>one function per file format]:::input
    reader --> check[Skip bad rows,<br/>count repeats]:::check
    check --> metrics[Weekly totals<br/>and pace]:::core
    metrics --> report[Report rows:<br/>text for each sport]:::core
    report --> html[Jinja2 template]:::output
    html --> page[(report.html)]:::data

    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

| File | Job |
| :--- | :--- |
| `reader.py` | Reads a file in one of the supported formats and turns each row into a `Workout` (day, sport, metres, seconds) |
| `metrics.py` | Weekly totals and average pace. Only numbers, no text or HTML |
| `report.py` | Turns the numbers into text such as `5:31 /km` and fills in the HTML template |
| `cli.py` | The `triathlon-report` command |

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| Average pace = total time ÷ total distance | Average of each session's pace | A 10 km run should count five times as much as a 2 km run. Averaging the session paces makes a week look faster than it was |
| Distance in whole metres, time in whole seconds | Kilometres and minutes as decimal numbers | Whole numbers add up exactly; units are converted only for display |
| Weeks run Monday to Sunday | Sunday to Saturday | The usual calendar week in Switzerland |
| Pace units: swim min/100 m, bike km/h, run min/km | One unit for all sports | The units triathletes use for each sport |
| Default week: the latest week in the file; `--week` picks another | Always the current week | Works for old logs too, and the report can be made again for any week |
| Bad rows are skipped and listed | Stop at the first bad row | One typo doesn't block the whole report |
| An exact repeat of a row is counted once | Count every row | A log pasted twice would otherwise double the week |
| A sport without training still gets a row ("no training") | Leave it out | A missing sport is worth seeing in a triathlon week |
| A new file format needs only one new function that turns its row into a `Workout` | A complete separate reader for each format | Skipping bad rows, counting repeats, the metrics and the report stay the same for every format |
| HTML from a Jinja2 template: an HTML file with placeholders that Python fills in | Build the HTML as strings in Python | The page layout stays in one HTML file, and the Python code stays free of HTML |

## Real-world relevance

- **Averages in reports:** an average of averages is wrong whenever the groups have different sizes, for example average order value per shop, or average response time per server.
- **Several input formats:** data often arrives from different systems in different shapes. Turning each format into one shared model early keeps the rest of the code the same.
- **Generated reports:** keeping the numbers and the presentation apart makes it easy to add another output, such as a PDF or an email, later.
- **Not covered:** charts, more than one week per report, other sports, files in other encodings.

## Run

From the repository root:

```powershell
uv run triathlon-report projects/05-triathlon-reporting/examples/training.csv --output projects/05-triathlon-reporting/examples/report.html
```

Output:

```text
Wrote the report for 2026-12-07 to 2026-12-13 to projects/05-triathlon-reporting/examples/report.html
  Swim: 2 sessions, 3.5 km, 1:56 /100 m
  Bike: 2 sessions, 165.0 km, 29.6 km/h
  Run: 3 sessions, 46.0 km, 5:31 /km
Repeated rows skipped: 1
Rows that couldn't be used: 3
  line 15: unknown sport: yoga
  line 18: missing distance_km
  line 19: distance must be positive: -5
```

Open [`examples/report.html`](./examples/report.html) in a browser to see the report with the comparison to the previous week. Without `--output`, the report is written to `report.html` in the current folder.

Other options:

```powershell
# another week: any day of that week
uv run triathlon-report projects/05-triathlon-reporting/examples/training.csv --week 2026-12-02

# the sports app's export format
uv run triathlon-report projects/05-triathlon-reporting/examples/app_export.csv --format app
```

The two formats:

```text
# --format simple (default)
date,sport,distance_km,duration
2026-12-07,swim,2.5,00:48:45

# --format app
start_time,activity_type,distance_m,moving_time_s
2026-12-07T06:30:00,Swim,2500,2925
```

Run the tests:

```powershell
uv run pytest projects/05-triathlon-reporting
```

## Learning roadmap

### 1. Decisions and model

- [x] Decide the file format, weeks, units and what happens to bad rows. Write the `Workout` model.

### 2. Read and check

- [x] Read the CSV, skip and list bad rows, count repeats once.

### 3. Metrics

- [x] Add up the totals per sport and week; work out pace from the totals.

### 4. Second format

- [x] Read a sports app's export without changing the metrics or the report.

### 5. Report

- [x] Write the HTML report with Jinja2, and the `triathlon-report` command.

### 6. Reflect

- [x] Add sample input and output, and document the decisions.

## Definition of done

- [x] Sample input and output show the intended result.
- [x] Totals and paces match hand-calculated values in the tests.
- [x] Bad rows are listed; repeated rows are counted once.
- [x] A sport without training is shown as "no training".
- [x] A second file format works without changes to the metrics or the report.
- [x] Ruff, mypy and pytest checks pass.
- [x] Key code paths can be explained without notes.
