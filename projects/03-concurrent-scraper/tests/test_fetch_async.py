import asyncio

import httpx
from race_scraper.fetch_async import fetch_all_async
from race_scraper.models import FailedUrl, RaceResult
from race_scraper.testserver import serve


async def run(
    urls: list[str], limit: int = 10
) -> tuple[list[RaceResult], list[FailedUrl]]:
    async with httpx.AsyncClient() as client:
        return await fetch_all_async(client, urls, limit)


def test_valid_pages_are_parsed_in_order() -> None:
    with serve() as server:
        urls = [f"{server.base_url}/results/{n}" for n in (1, 2, 3)]
        results, failed = asyncio.run(run(urls))
    assert [r.url for r in results] == urls
    assert failed == []


def test_failures_are_reported() -> None:
    with serve() as server:
        base = server.base_url
        urls = [f"{base}/missing/1", f"{base}/broken/2", f"{base}/results/3"]
        results, failed = asyncio.run(run(urls))
    assert [r.url for r in results] == [f"{base}/results/3"]
    assert failed == [
        FailedUrl(f"{base}/missing/1", "HTTP 404"),
        FailedUrl(f"{base}/broken/2", "missing time"),
    ]


def test_never_more_than_limit_requests_at_once() -> None:
    with serve(delay=0.05) as server:
        urls = [f"{server.base_url}/results/{n}" for n in range(30)]
        results, _ = asyncio.run(run(urls, limit=5))
        busiest = server.max_in_flight
    assert len(results) == 30
    assert 1 < busiest <= 5


def test_slow_page_times_out() -> None:
    async def run_with_timeout(
        urls: list[str],
    ) -> tuple[list[RaceResult], list[FailedUrl]]:
        async with httpx.AsyncClient(timeout=0.5) as client:
            return await fetch_all_async(client, urls)

    with serve() as server:
        base = server.base_url
        urls = [f"{base}/slow/1", f"{base}/results/2"]
        results, failed = asyncio.run(run_with_timeout(urls))
    assert [r.url for r in results] == [f"{base}/results/2"]
    assert failed == [FailedUrl(f"{base}/slow/1", "timeout")]
