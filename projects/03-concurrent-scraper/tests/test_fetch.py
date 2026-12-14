import httpx
from race_scraper.fetch import fetch_all_sequential
from race_scraper.models import FailedUrl
from race_scraper.testserver import running_server


def test_valid_pages_are_parsed_in_order() -> None:
    with running_server() as base, httpx.Client() as client:
        urls = [f"{base}/results/1", f"{base}/results/2"]
        results, failed = fetch_all_sequential(client, urls)
    assert [r.url for r in results] == urls
    assert results[0].athlete == "Ben Keller"
    assert failed == []


def test_failures_are_reported_and_the_rest_continues() -> None:
    with running_server() as base, httpx.Client() as client:
        urls = [
            f"{base}/missing/1",
            f"{base}/unavailable/2",
            f"{base}/broken/3",
            f"{base}/results/4",
        ]
        results, failed = fetch_all_sequential(client, urls)
    assert [r.url for r in results] == [f"{base}/results/4"]
    assert failed == [
        FailedUrl(f"{base}/missing/1", "HTTP 404"),
        FailedUrl(f"{base}/unavailable/2", "HTTP 503"),
        FailedUrl(f"{base}/broken/3", "missing time"),
    ]


def test_server_that_is_down_is_reported() -> None:
    with running_server() as base:
        pass  # the server stops here, so the address no longer answers
    with httpx.Client() as client:
        results, failed = fetch_all_sequential(client, [f"{base}/results/1"])
    assert results == []
    assert failed[0].url == f"{base}/results/1"


def test_slow_page_times_out() -> None:
    with running_server() as base, httpx.Client(timeout=0.5) as client:
        results, failed = fetch_all_sequential(client, [f"{base}/slow/1"])
    assert results == []
    assert failed == [FailedUrl(f"{base}/slow/1", "timeout")]
