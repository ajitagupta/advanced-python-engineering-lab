<p align="center">
  <img src="../../images/m03-concurrent-scraper.svg" width="120" alt="M03 logo">
</p>

# M03: Concurrent Web Scraper

`asyncio` · `threads` · `httpx` · `BeautifulSoup` · `dependency injection`

[← Lab overview](../../README.md)

## Problem

**Problem:** Fetching many web pages one after another is slow, because most of the time is spent waiting for the server to answer. Sending all requests at once is fast, but can overload the server.

**User:** Someone who needs data from a list of pages, for example race results.

**Outcome:** A command that fetches several pages at the same time (concurrently), never more than a fixed limit, extracts athlete, discipline and time, and reports every page it could not use.

## Scope

**Core features**

- Read a list of URLs from a file and skip duplicates.
- Fetch pages concurrently: while one request waits for its answer, others are sent. At most 10 are open at a time.
- Extract athlete, discipline and time from each page.
- Report pages that fail (HTTP errors, timeouts, missing fields) without stopping.
- Write the results to a JSON Lines file: one JSON object per line, as in M02.

**Out of scope**

- Retries and rate limits per second.
- Checking `robots.txt`, the file where a website says which pages automated tools may fetch. Not needed here, since only a local test server is used.
- Logging in, or pages built with JavaScript.
- Real websites in tests and benchmarks: a local test server is used instead.

## Design

```mermaid
flowchart LR
    file[(URL file)]:::data --> dedup[Remove duplicates]:::check
    dedup --> tasks
    subgraph engine [Concurrency engine]
        tasks[asyncio tasks]:::core <--> limit[Limit:<br/>10 at once]:::core
    end
    server[(Test server)]:::data <-. HTTP .-> tasks
    tasks --> parser[HTML parser]:::check
    parser --> writer[JSON Lines writer]:::output
    tasks -. failures .-> summary[Summary]:::output

    classDef data fill:#F3F4F6,stroke:#6B7280,color:#111827
    classDef input fill:#DBEAFE,stroke:#2563EB,color:#1E3A8A
    classDef check fill:#FEF3C7,stroke:#D97706,color:#78350F
    classDef core fill:#DCFCE7,stroke:#16A34A,color:#14532D
    classDef output fill:#EDE9FE,stroke:#7C3AED,color:#4C1D95
    style engine fill:#FFFFFF,stroke:#9CA3AF,stroke-dasharray:4 4,color:#374151
```

<sub>Grey: files and external systems · Blue: input · Amber: validation · Green: core logic · Purple: output</sub>

How the parts work together:

- **asyncio task:** each URL is fetched by its own task, a function that can pause at `await` while it waits for the server. While one task waits, the others can run.
- **Semaphore:** a counter with 10 slots. A task takes a free slot before it sends its request and gives it back when it's done, so at most 10 requests are open at the same time.
- **Dependency injection:** the HTTP client is created outside the fetch functions and passed in as a parameter. The tests and the command-line tool decide which server and timeout are used, without changing the functions.

## Decisions

| Decision | Alternative | Why |
| :--- | :--- | :--- |
| At most 10 requests at once | No limit | Much faster than one at a time, but the server never gets more than 10 requests at once |
| No retries: a failed page is reported straight away | Retry temporary errors (503, timeout) | Simpler and predictable; the summary shows which pages to fetch again |
| Duplicate URLs are fetched once; repeats are counted in the summary | Fetch every line | No wasted requests and no duplicate results |
| Timeout of 5 seconds per page, changeable with `--timeout` | No timeout | One page that never answers can't block a slot forever |
| A failed page (404, 503, timeout, missing field) is reported and skipped | Stop at the first error | One bad page doesn't stop the rest |
| The HTTP client is passed in as a parameter (dependency injection) | Each function creates its own client | Tests can use a local server and a short timeout without changing the functions |
| Tests and benchmarks use a local test server | Real websites | Results are reproducible, and no real server gets the load |
| The command-line tool uses asyncio | Threads | Both were similarly fast at a limit of 10; asyncio was the main topic of this project |
| If some pages fail, the command still ends with exit code 0; only a URL file that can't be read gives 1 | Exit code 1 if any page fails | The run finished, and failures are listed in the summary |

The exit code is the number a program returns when it ends: 0 means success, anything else means failure.

## Experiment

**Question:** How do sequential, threaded and asyncio fetching compare for the same pages and the same limit?

**Method:** 50, 200 and 500 pages from the local test server, which waits 0.05 s before each answer. Threads and asyncio both use a limit of 10. The test server counts the most requests it is handling at the same moment ("Most at once"), and all versions must return the same results. Python 3.14 on Windows. Script: [`benchmarks/run_scraper_benchmark.py`](./benchmarks/run_scraper_benchmark.py).

**Results:**

| Pages | Version | Time (s) | Pages per second | Most at once |
| ---: | :--- | ---: | ---: | ---: |
| 50 | Sequential | 3.6 | 14 | 1 |
| 50 | Threads | 0.9 | 54 | 10 |
| 50 | asyncio | 0.5 | 100 | 10 |
| 200 | Sequential | 13.5 | 15 | 1 |
| 200 | Threads | 1.8 | 112 | 10 |
| 200 | asyncio | 2.2 | 90 | 10 |
| 500 | Sequential | 34.2 | 15 | 1 |
| 500 | Threads | 3.8 | 133 | 10 |
| 500 | asyncio | 4.2 | 120 | 10 |

**Conclusion:**

- Sequential fetching is limited by waiting: about 15 pages per second, however many pages there are.
- Threads and asyncio are both about 8–9× faster, and neither ever had more than 10 requests open.
- asyncio is not automatically faster: with a limit of 10, threads were slightly ahead for 200 and 500 pages. The best possible rate here is 200 pages per second: 10 requests at once, each taking 0.05 s.

## Real-world relevance

- **Many API calls:** integrations often fetch data from many endpoints. Waiting for several answers at once cuts the runtime roughly by the limit.
- **Protecting the other system:** a fixed limit keeps a client's or partner's server from being overloaded by one batch job.
- **Timeouts and failure reports:** one slow or broken endpoint doesn't block or silently break the whole run.
- **Not covered:** retries, rate limits per second, logging in, pages that need JavaScript.

## Run

Start the local test server in one terminal. It prints its address:

```powershell
uv run python -m race_scraper.testserver
```

In a second terminal, from the repository root, with a file `urls.txt` that has one URL per line:

```powershell
uv run race-scraper urls.txt --output results.jsonl --timeout 1
```

Example with five valid pages, one repeated URL, a missing page, a broken page and a slow page:

```text
Wrote 5 results to results.jsonl
Duplicate URLs skipped: 1
Failed pages: 3
  http://127.0.0.1:<port>/missing/7: HTTP 404
  http://127.0.0.1:<port>/broken/8: missing time
  http://127.0.0.1:<port>/slow/9: timeout
```

One line of `results.jsonl`:

```json
{"url": "http://127.0.0.1:<port>/results/1", "athlete": "Ben Keller", "discipline": "Bike 40 km", "time": "00:21:07"}
```

Run the experiment:

```powershell
uv run python projects/03-concurrent-scraper/benchmarks/run_scraper_benchmark.py
```

## Learning roadmap

### 1. Discover and model

- [x] Decide pages, limit, retries and duplicates. Learn concurrency vs. parallelism with a small thread example.

### 2. Test server and baseline

- [x] Build a local test server. Write the duplicate check, the parser and a sequential fetcher.

### 3. asyncio with a limit

- [x] Learn `async`/`await`, the event loop and `gather`. Write the async fetcher with a semaphore.

### 4. Timeouts and command-line tool

- [x] Add a timeout per page, report timeouts clearly, and combine everything in `race-scraper`.

### 5. Compare execution models

- [x] Add a threaded version and compare sequential, threads and asyncio with the same limit.

### 6. Reflect

- [x] Add sample output and the experiment results.

## Definition of done

- [x] Sample input and output show the intended result.
- [x] Failed pages (404, 503, timeout, missing field, server down) are reported, and the other pages continue.
- [x] Never more than the limit of requests at once, checked by a test.
- [x] Duplicate URLs are fetched only once.
- [x] Ruff, mypy and pytest checks pass.
- [x] The experiment script and results are reproducible.
- [x] Key code paths can be explained without notes.
