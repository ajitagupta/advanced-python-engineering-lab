<p align="center">
  <img src="../../images/m02-pdf-processing.svg" width="120" alt="M02 logo">
</p>

# M02: PDF Processing Engine

`generators` · `context managers` · `JSON Lines` · `tracemalloc`

[← Lab overview](../../README.md)

## Problem

**Problem:** Getting the text out of many PDFs means opening each file by hand. A simple script that collects all text in memory before writing it gets slow and heavy on large folders.
**User:** Someone who needs the text of a folder of PDFs for search, reporting or further processing.
**Outcome:** A command that writes the text of every page to one JSON Lines file, with low and steady memory use, and reports every file it could not read.

## Scope

**Core features**

- Find all PDFs in a folder and its subfolders, in a fixed order.
- Extract the text of every page, one record per page.
- Write each record to the output file as soon as it is extracted.
- Report files that cannot be read, without stopping the others.

**Out of scope**

- Text recognition (OCR) for scanned pages.
- Tables, layout or images.
- Recovering passwords.

## Design

```mermaid
flowchart LR
    folder[(PDF folder)]:::data --> finder[File finder]:::input
    finder --> parser[Parser adapter<br/>pypdf]:::input
    parser --> iter[Page record<br/>generator]:::core
    iter --> writer[JSONL writer]:::output
    writer --> out[(output.jsonl)]:::data
    parser -. failed files .-> errors[Error summary]:::output
    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

Files are opened one at a time and closed with context managers. Pages are produced one at a time by a generator, so no step collects all records in a list.

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| One record per page | One record per file | Records stay small, and a search result can point to a page |
| Pages without text are kept, with empty text | Skip them | Page numbers stay complete, and scanned pages are easy to find |
| Encrypted PDFs: try an empty password, else report the file | Always report as failed | Many encrypted PDFs open without a real password |
| Include subfolders, sorted by path | Top folder only | Real folders are nested, and sorting gives the same output on every run |
| JSON Lines output | One JSON array | Each line can be written and read on its own |
| A file that fails is reported and skipped | Stop at the first error | One bad file must not block the rest |
| If a file fails partway, its earlier pages stay in the output and the report says after which page | Write a file's pages only if all succeed | Keeps streaming, and the report shows exactly what is missing |
| Failed files don't change the exit code; only a missing folder returns 1 | Return an error code when any file fails | The run completed, and failures are listed in the summary |

## Experiment

**Question:** How much memory does collecting all pages before writing use, compared with writing each page as soon as it is extracted? How does that change as the number of PDFs grows?
**Method:** Batches of generated PDFs of increasing size, the same input for both versions. Check that both write identical output. Measure peak memory with `tracemalloc` and the elapsed time. `tracemalloc` counts Python allocations only, not the memory of the whole process.
**Results:** To do.
**Conclusion:** To do.

## Real-world relevance

To do.

## Run

From the repository root:

```powershell
uv run pdf-extract <folder> --output pages.jsonl
```

## Learning roadmap

### 1. Discover and model

- [x] Define the output record and the error report. Study iterators, generators, lazy evaluation and context managers.

### 2. Build the baseline

- [x] Extract text with pypdf, collect all records in a list, then write them. Handle empty, corrupt and encrypted PDFs.

### 3. Stream the pipeline

- [x] Yield records one at a time and write each line as it arrives. Keep the file order fixed and make failures visible.

### 4. Test and measure

- [ ] Test expected text, broken and encrypted files, empty folders and that every file is closed. Run the experiment.

### 5. Reflect

- [ ] Add sample input and output, and fill in the experiment results.

## Definition of done

- [ ] Sample input and output show the intended result.
- [ ] Known text is extracted correctly, and the output is valid JSON Lines.
- [ ] A broken file does not stop the others, and every failure is reported.
- [ ] Every file is closed, even when extraction fails.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] The experiment script and results are reproducible.
- [ ] Key code paths can be explained without notes.
