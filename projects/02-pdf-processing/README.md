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
- Extract the text of every page, one output line per page.
- Write each page to the output file as soon as it is read.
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
    parser --> iter[Page<br/>generator]:::core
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

Files are opened one at a time and closed with context managers. Pages are produced one at a time by a generator, so no step collects all pages in a list.

## Decisions

Each line of the output file is one JSON object for one page: `{"file": ..., "page": ..., "text": ...}`.

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| One output line per page | One line per PDF file | Lines stay small, and each line says which page the text comes from |
| A page without text is written with `"text": ""` | Leave the page out | Page numbers have no gaps, and blank or scanned pages are easy to find |
| Encrypted PDF: try an empty password; if that fails, report the file | Report every encrypted PDF | Many encrypted PDFs have no real password and open normally |
| Read subfolders too, sorted by path | Only the top folder | Real document folders are nested, and a fixed order gives the same output on every run |
| JSON Lines output (one JSON object per line) | One JSON list with all pages | Each line can be written as soon as a page is read, and read back one at a time |
| A file that can't be read is reported and skipped | Stop at the first bad file | One bad file shouldn't stop the others |
| If a file breaks partway, the pages before the error stay in the output, the rest of that file is skipped, and the file is listed as failed with the last page that worked. The tool then continues with the next file. | Write a file's pages only when all of them worked | The tool keeps writing page by page. The output alone doesn't show the gap, so the summary lists it |
| If some files fail, the command still ends with exit code 0; only an input folder that doesn't exist gives 1 | Exit code 1 if any file fails | The run finished, and failures are listed in the summary |

The exit code is the number a program returns when it ends: 0 means success, anything else means failure.

## Experiment

**Question:** How much memory does collecting all pages before writing use, compared with writing each page as soon as it is extracted? How does that change as the number of PDFs grows?

**Method:** 10, 100 and 500 generated PDFs with 10 pages each and about 300 words per page, created with a fixed seed in a temporary folder. Both versions read the same files and must write identical output. One warm-up run first, so both start with the same disk cache. Peak memory is measured with `tracemalloc`, which counts Python allocations only, not the whole process. Time is measured in a separate run. Python 3.14 on Linux. Script: [`benchmarks/run_pdf_benchmark.py`](./benchmarks/run_pdf_benchmark.py).

**Results:**

| Files | Pages | Collect first (MiB) | Streaming (MiB) | Collect first (s) | Streaming (s) |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 100 | 1.4 | 1.4 | 0.1 | 0.1 |
| 100 | 1,000 | 4.4 | 2.4 | 1.2 | 1.5 |
| 500 | 5,000 | 14.8 | 3.5 | 6.1 | 7.3 |

**Conclusion:**

- Memory for the collect-first version grows with the number of pages: above a fixed base of about 1.3 MiB, 5× more pages need about 5× more memory.
- Streaming stays low. Its small growth is pypdf objects waiting for Python's garbage collector, not pages in use: after `gc.collect()`, almost nothing was left.
- Both take about the same time. The benefit of streaming is memory, not speed.
- The tool uses streaming.

## Real-world relevance

- **Document ingestion:** search indexes and AI tools often need the text of many documents. JSON Lines output can be loaded one line at a time.
- **Large batch jobs:** streaming keeps memory low, so the same tool works for 10 or 100,000 files.
- **Failure isolation:** a broken file is reported and skipped, so a long batch job doesn't stop on one bad document.
- **Not covered:** scanned PDFs (OCR), tables and layout, processing files in parallel.

## Run

From the repository root:

```powershell
uv run pdf-extract <folder> --output pages.jsonl
```

Example with the files in [`examples/pdfs`](./examples/pdfs):

| Input file | What it is | Result |
| :--- | :--- | :--- |
| `invoice.pdf` | 2 pages | Both pages in the output |
| `2026/report.pdf` | 2 pages, the second one blank | Both pages; the blank one with empty text |
| `protected.pdf` | Encrypted, empty password | Opens; its page is in the output |
| `secret.pdf` | Encrypted, real password | Reported as failed |
| `broken.pdf` | Not a real PDF | Reported as failed |

```powershell
uv run pdf-extract projects/02-pdf-processing/examples/pdfs --output projects/02-pdf-processing/examples/pages.jsonl
```

```text
invalid pdf header: b'not a'
EOF marker not found
Wrote 5 pages to projects/02-pdf-processing/examples/pages.jsonl
Failed files: 2
  broken.pdf: PdfStreamError: Stream has ended unexpectedly
  secret.pdf: EncryptedPdfError: needs a password
```

The first two lines are warnings from pypdf about the broken file. Output in [`examples/pages.jsonl`](./examples/pages.jsonl):

```json
{"file": "2026/report.pdf", "page": 1, "text": "Annual report 2026"}
{"file": "2026/report.pdf", "page": 2, "text": ""}
{"file": "invoice.pdf", "page": 1, "text": "Invoice 001 Total CHF 240.00"}
{"file": "invoice.pdf", "page": 2, "text": "Terms and conditions"}
{"file": "protected.pdf", "page": 1, "text": "Protected memo"}
```

Run the experiment:

```powershell
uv run python projects/02-pdf-processing/benchmarks/run_pdf_benchmark.py
```

## Learning roadmap

### 1. Discover and model

- [x] Define the output line and the error report. Study iterators, generators, lazy evaluation and context managers.

### 2. Build the baseline

- [x] Extract text with pypdf, collect all pages in a list, then write them. Handle empty, corrupt and encrypted PDFs.

### 3. Stream the pipeline

- [x] Yield pages one at a time and write each line as it arrives. Keep the file order fixed and make failures visible.

### 4. Test and measure

- [x] Test expected text, broken and encrypted files, empty folders and that every file is closed. Run the experiment.

### 5. Reflect

- [x] Add sample input and output, and fill in the experiment results.

## Definition of done

- [x] Sample input and output show the intended result.
- [x] Known text is extracted correctly, and the output is valid JSON Lines.
- [x] A broken file does not stop the others, and every failure is reported.
- [x] Every file is closed, even when extraction fails.
- [x] Ruff, mypy and pytest checks pass.
- [x] The experiment script and results are reproducible.
- [x] Key code paths can be explained without notes.
