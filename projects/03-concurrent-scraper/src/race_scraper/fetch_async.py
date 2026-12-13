import asyncio

import httpx

from race_scraper.models import FailedUrl, RaceResult
from race_scraper.parser import parse_result


async def fetch_one(
    client: httpx.AsyncClient, url: str, limit: asyncio.Semaphore
) -> RaceResult | FailedUrl:
    """Fetch and parse one URL, while holding one of the `limit` slots."""
    async with limit:
        try:
            page = await client.get(url)
            page.raise_for_status()
            return parse_result(url, page.text)
        except httpx.TimeoutException:
            return FailedUrl(url, "timeout")
        except httpx.HTTPStatusError as error:
            return FailedUrl(url, f"HTTP {error.response.status_code}")
        except (httpx.HTTPError, ValueError) as error:
            return FailedUrl(url, str(error))


async def fetch_all_async(
    client: httpx.AsyncClient, urls: list[str], limit: int = 10
) -> tuple[list[RaceResult], list[FailedUrl]]:
    """Fetch and parse all URLs concurrently, at most `limit` at a time."""
    slots = asyncio.Semaphore(limit)
    outcomes = await asyncio.gather(*(fetch_one(client, url, slots) for url in urls))
    results = [o for o in outcomes if isinstance(o, RaceResult)]
    failed = [o for o in outcomes if isinstance(o, FailedUrl)]
    return results, failed
