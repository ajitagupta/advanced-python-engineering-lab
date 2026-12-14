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
            page = client.get(url)
            page.raise_for_status()  # a 4xx or 5xx answer becomes an error
            results.append(parse_result(url, page.text))
        except httpx.TimeoutException:
            failed.append(FailedUrl(url, "timeout"))
        except httpx.HTTPStatusError as error:
            failed.append(FailedUrl(url, f"HTTP {error.response.status_code}"))
        except (httpx.HTTPError, ValueError) as error:
            # no answer from the server, or a field missing on the page
            failed.append(FailedUrl(url, str(error)))

    return results, failed
