"""Threaded version, used to compare execution models in the benchmark."""

from concurrent.futures import ThreadPoolExecutor

import httpx

from race_scraper.models import FailedUrl, RaceResult
from race_scraper.parser import parse_result


def fetch_one_sync(client: httpx.Client, url: str) -> RaceResult | FailedUrl:
    try:
        page = client.get(url)
        page.raise_for_status()
        return parse_result(url, page.text)
    except httpx.HTTPStatusError as error:
        return FailedUrl(url, f"HTTP {error.response.status_code}")
    except httpx.TimeoutException:
        return FailedUrl(url, "timeout")
    except (httpx.HTTPError, ValueError) as error:
        return FailedUrl(url, str(error))


def fetch_all_threaded(
    client: httpx.Client, urls: list[str], limit: int = 10
) -> tuple[list[RaceResult], list[FailedUrl]]:
    """Fetch and parse all URLs with `limit` worker threads."""
    with ThreadPoolExecutor(max_workers=limit) as pool:
        outcomes = list(pool.map(lambda url: fetch_one_sync(client, url), urls))
    results = [o for o in outcomes if isinstance(o, RaceResult)]
    failed = [o for o in outcomes if isinstance(o, FailedUrl)]
    return results, failed
