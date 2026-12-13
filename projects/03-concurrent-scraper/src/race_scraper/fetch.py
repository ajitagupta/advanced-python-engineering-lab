import httpx

from race_scraper.models import FailedUrl, RaceResult
from race_scraper.parser import parse_result


def fetch_all_sequential(
    client: httpx.Client, urls: list[str]
) -> tuple[list[RaceResult], list[FailedUrl]]:
    """Fetch and parse each URL, one after another.

    A page that can't be fetched or parsed is added to the failed list,
    and the loop continues with the next URL.
    """
    results: list[RaceResult] = []
    failed: list[FailedUrl] = []

    for url in urls:
        try:
            # 1. fetch the page with the client
            # 2. turn a 4xx/5xx answer into an error
            # 3. parse the page and add the result to `results`
            page = client.get(url)
            page.raise_for_status()
            results.append(parse_result(url, page.text))
        except httpx.HTTPStatusError as error:
            # the server answered 4xx/5xx → add a FailedUrl with "HTTP <code>"
            failed.append(FailedUrl(url, f"HTTP {error.response.status_code}"))
        except (httpx.HTTPError, ValueError) as error:
            # no answer, or the parser found a missing field → add a FailedUrl
            # with str(error) as the reason
            failed.append(FailedUrl(url, str(error)))

    return results, failed
