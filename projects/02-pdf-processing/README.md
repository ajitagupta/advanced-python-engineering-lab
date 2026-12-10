<p align="center">
  <img src="logo.svg" width="120" alt="M02 logo">
</p>

# M02: PDF Processing Engine

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Product brief

**Problem:** Extract text and metadata from batches of digital PDFs without manual copying or loading unnecessary results into memory.

**Target user:** An engineer or analyst processing a directory of documents for downstream search or reporting.

**Outcome:** A CLI that streams extracted document/page records to JSON Lines and produces an error summary.

**Scope:** Digitally generated PDFs, text and basic metadata. No OCR, arbitrary table reconstruction or password recovery.

## System design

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

Isolate per-file failures; close resources with context managers.

Before implementation, sketch the component boundaries, input/output contracts and expected failure behavior. Record at least one alternative and why the selected design is appropriate.

## Learning roadmap

### 1. Discover and explore

- [ ] Define output fields (file name, page number, text, metadata). Study iterators, generator exhaustion, lazy evaluation, context managers and resource lifetime.

### 2. Build an eager baseline

- [ ] Use pypdf on known fixtures and collect all extraction results before writing. Define behavior for empty, corrupt and encrypted PDFs.

### 3. Stream the pipeline

- [ ] Introduce a parser protocol, yield records incrementally, and write JSONL as records arrive. Ensure deterministic file ordering and handle partial failures explicitly.

### 4. Test and measure

- [ ] Test expected text, metadata, invalid documents, empty folders and resource closure. Compare eager vs streaming using identical inputs, tracemalloc and wall-clock timing.

### 5. Reflect

- [ ] Document what memory measurements actually include, limitations of PDF text extraction and which abstraction is justified.

## Engineering experiment

Extract repeated fixture batches of increasing size with both implementations. Compare output equivalence, peak Python allocations and elapsed time. Distinguish Python allocation measurements from process memory.

Record the environment, workload, baseline, measurement method, repeated results and limitations. A negative result is valid if the comparison is fair.

## Definition of done

- [ ] Intended user outcome is demonstrated with sample input and output.
- [ ] Known text matches; corrupt file does not abort valid files; every resource closes; output parses as JSONL; partial failures are visible.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] Benchmark script and results are reproducible.
- [ ] README includes actual run commands once implemented.
- [ ] Product decisions, architecture choices and trade-offs are documented.
- [ ] Key code paths can be explained independently.

## Reflection questions

- When does a generator help, and when does it not?
- What does tracemalloc measure?
- Why choose JSONL rather than one large JSON array?

## Evidence of learning

Keep implementation, tests, examples, benchmarks and a concise decision log in this folder. Use AI-assisted development to investigate alternatives, not to bypass independent reasoning.
