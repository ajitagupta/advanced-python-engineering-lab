"""Compare sequential, threaded and async fetching against the local test server.

Run from the repository root:
    uv run python projects/03-concurrent-scraper/benchmarks/run_scraper_benchmark.py
"""

import asyncio
import platform
import time
from collections.abc import Callable

import httpx
from race_scraper.fetch import fetch_all_sequential
from race_scraper.fetch_async import fetch_all_async
from race_scraper.fetch_threads import fetch_all_threaded
from race_scraper.models import FailedUrl, RaceResult
from race_scraper.testserver import serve

PAGE_COUNTS = (50, 200, 500)
DELAY = 0.05
LIMIT = 10

Outcome = tuple[list[RaceResult], list[FailedUrl]]


def sequential(urls: list[str]) -> Outcome:
    with httpx.Client() as client:
        return fetch_all_sequential(client, urls)


def threaded(urls: list[str]) -> Outcome:
    with httpx.Client() as client:
        return fetch_all_threaded(client, urls, LIMIT)


def with_asyncio(urls: list[str]) -> Outcome:
    async def run() -> Outcome:
        async with httpx.AsyncClient() as client:
            return await fetch_all_async(client, urls, LIMIT)

    return asyncio.run(run())


VERSIONS: dict[str, Callable[[list[str]], Outcome]] = {
    "Sequential": sequential,
    "Threads": threaded,
    "asyncio": with_asyncio,
}


def main() -> None:
    print(f"Python {platform.python_version()} on {platform.system()}")
    print(f"Server delay {DELAY} s per page, limit {LIMIT} requests at once")
    print()
    print("| Pages | Version | Time (s) | Pages per second | Most at once |")
    print("| ---: | :--- | ---: | ---: | ---: |")
    for count in PAGE_COUNTS:
        expected: Outcome | None = None
        for name, version in VERSIONS.items():
            with serve(delay=DELAY) as server:
                urls = [f"{server.base_url}/results/{n}" for n in range(count)]
                start = time.perf_counter()
                outcome = version(urls)
                seconds = time.perf_counter() - start
                busiest = server.max_in_flight
            texts = [(r.athlete, r.discipline, r.time) for r in outcome[0]]
            if expected is None:
                expected = outcome
            elif texts != [(r.athlete, r.discipline, r.time) for r in expected[0]]:
                raise SystemExit(f"{name} gave different results")
            rate = count / seconds
            print(f"| {count} | {name} | {seconds:.1f} | {rate:.0f} | {busiest} |")


if __name__ == "__main__":
    main()
