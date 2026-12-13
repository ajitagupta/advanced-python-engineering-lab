import httpx
from race_scraper.fetch_threads import fetch_all_threaded
from race_scraper.models import FailedUrl
from race_scraper.testserver import serve


def test_threads_give_results_in_order_and_respect_the_limit() -> None:
    with serve(delay=0.05) as server, httpx.Client() as client:
        base = server.base_url
        urls = [f"{base}/results/{n}" for n in range(20)] + [f"{base}/missing/1"]
        results, failed = fetch_all_threaded(client, urls, limit=5)
        busiest = server.max_in_flight
    assert [r.url for r in results] == urls[:20]
    assert failed == [FailedUrl(f"{base}/missing/1", "HTTP 404")]
    assert 1 < busiest <= 5
