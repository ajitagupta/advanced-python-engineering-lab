<p align="center">
  <img src="logo.svg" width="120" alt="M03 logo">
</p>

# M03: Concurrent Web Scraper

[← Lab overview](../../README.md) · [Study timeline](../../TIMELINE.md)

## Product brief

**Problem:** Retrieve information from permitted pages efficiently while remaining predictable under slow responses and failures.

**Target user:** An analyst collecting structured data from a small set of approved public pages.

**Outcome:** A configurable scraper with normalized output, request statistics, bounded parallelism and graceful failure handling.

**Scope:** One parser and approved URLs; local simulated HTTP server for benchmarks. No access-control bypass, browser automation or distributed queue.

## System design

```mermaid
flowchart LR
    urls[(Approved URLs)]:::data --> source[URL source]:::input
    subgraph engine [Concurrency engine]
        workers[Bounded fetch workers]:::core <--> retry[Retry and<br/>rate limit policy]:::core
    end
    source --> workers
    server[(Local test server)]:::data <-. HTTP .-> workers
    workers --> parser[HTML parser]:::check
    parser --> norm[Normalise and<br/>deduplicate]:::check
    norm --> writer[Result writer]:::output
    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    style engine fill:#FFFFFF,stroke:#9CA3AF,stroke-dasharray:4 4,color:#374151
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

Separate transport, retry policy and parser.

Before implementation, sketch the component boundaries, input/output contracts and expected failure behavior. Record at least one alternative and why the selected design is appropriate.

## Learning roadmap

### 1. Discover and baseline

- [ ] Define target fields, allowed sources and acceptable failure behavior. Build a synchronous HTTPX client and local deterministic server with delay/error fixtures.

### 2. Learn concurrency

- [ ] Study event loop, coroutine, task, await, blocking I/O and the GIL. Implement async fetch using a shared client and a bounded semaphore or worker pool.

### 3. Design resilience

- [ ] Add timeouts, bounded retries for transient failures, backoff, rate limiting and cancellation cleanup. Respect Retry-After where applicable; distinguish permanent errors.

### 4. Compare execution models

- [ ] Implement threaded fetching for comparison; run sequential, threaded and asyncio approaches with identical concurrency limits. Explore process pools separately on a controlled CPU-bound parser.

### 5. Test failure modes

- [ ] Simulate timeouts, 429/503, malformed HTML and duplicate URLs. Verify concurrency caps, retry limits, cancellation and partial output using local fixtures.

### 6. Reflect and simplify

- [ ] Summarize throughput, latency and errors; select the simplest model meeting the stated requirements. Document ethical scraping constraints and limitations.

## Engineering experiment

For fixed local server delays and URL counts, compare sequential, bounded threads and bounded asyncio with repeated trials. Measure throughput, latency, failure rate and maximum in-flight requests; keep rate limits equal.

Record the environment, workload, baseline, measurement method, repeated results and limitations. A negative result is valid if the comparison is fair.

## Definition of done

- [ ] Intended user outcome is demonstrated with sample input and output.
- [ ] Retries terminate, permanent errors are not retried indiscriminately, concurrency is capped, cancellation closes clients, malformed pages are reported and valid output is preserved.
- [ ] Ruff, mypy and pytest checks pass.
- [ ] Benchmark script and results are reproducible.
- [ ] README includes actual run commands once implemented.
- [ ] Product decisions, architecture choices and trade-offs are documented.
- [ ] Key code paths can be explained independently.

## Reflection questions

- Why is async I/O not automatically faster for CPU-bound work?
- What is the difference between concurrency and parallelism?
- What retry behavior can amplify an outage?

## Evidence of learning

Keep implementation, tests, examples, benchmarks and a concise decision log in this folder. Use AI-assisted development to investigate alternatives, not to bypass independent reasoning.
