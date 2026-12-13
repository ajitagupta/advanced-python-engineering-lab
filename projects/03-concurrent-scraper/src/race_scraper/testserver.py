"""A small local web server with fake race-result pages, for tests and benchmarks.

Paths:
    /results/<n>      a valid result page
    /broken/<n>       a page without the time field
    /missing/<n>      404 Not Found
    /unavailable/<n>  503 Service Unavailable
    /slow/<n>         a valid result page, after an extra 2 seconds

Every response waits `delay` seconds first, like a slow real server.
Run it on its own with: uv run python -m race_scraper.testserver
"""

import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ATHLETES = ("Anna Muster", "Ben Keller", "Chiara Rossi", "David Meier", "Eva Huber")
DISCIPLINES = ("Swim 1.5 km", "Bike 40 km", "Run 10 km")


def result_page(number: int, with_time: bool = True) -> str:
    athlete = ATHLETES[number % len(ATHLETES)]
    discipline = DISCIPLINES[number % len(DISCIPLINES)]
    minutes, seconds = 20 + number % 40, number * 7 % 60
    time_line = (
        f'<p class="time">00:{minutes:02d}:{seconds:02d}</p>' if with_time else ""
    )
    return (
        "<html><body>"
        f'<h1 class="athlete">{athlete}</h1>'
        f'<p class="discipline">{discipline}</p>'
        f"{time_line}"
        "</body></html>"
    )


class ResultServer(ThreadingHTTPServer):
    """Also counts how many requests are handled at the same time."""

    daemon_threads = True
    delay = 0.0

    def __init__(self, address: tuple[str, int]) -> None:
        super().__init__(address, Handler)
        self.lock = threading.Lock()
        self.in_flight = 0
        self.max_in_flight = 0

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.server_port}"


class Handler(BaseHTTPRequestHandler):
    server: ResultServer

    def do_GET(self) -> None:
        server = self.server
        with server.lock:
            server.in_flight += 1
            server.max_in_flight = max(server.max_in_flight, server.in_flight)
        try:
            time.sleep(server.delay)
            self.answer()
        finally:
            with server.lock:
                server.in_flight -= 1

    def answer(self) -> None:
        parts = self.path.strip("/").split("/")
        kind, number = (parts + [""])[:2]
        if not number.isdigit():
            self.reply(404, "not found")
        elif kind == "results":
            self.reply(200, result_page(int(number)))
        elif kind == "broken":
            self.reply(200, result_page(int(number), with_time=False))
        elif kind == "unavailable":
            self.reply(503, "try again later")
        elif kind == "slow":
            time.sleep(2)
            self.reply(200, result_page(int(number)))
        else:
            self.reply(404, "not found")

    def reply(self, status: int, body: str) -> None:
        data = body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, format: str, *args: object) -> None:
        """Keep the console quiet."""


@contextmanager
def serve(delay: float = 0.0) -> Iterator[ResultServer]:
    """Start the server in a background thread and yield it."""
    server = ResultServer(("127.0.0.1", 0))
    server.delay = delay
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield server
    finally:
        server.shutdown()
        server.server_close()


@contextmanager
def running_server(delay: float = 0.0) -> Iterator[str]:
    """Start the server and yield only its base URL."""
    with serve(delay) as server:
        yield server.base_url


if __name__ == "__main__":
    with running_server(delay=0.2) as base_url:
        print(f"Serving race results at {base_url}/results/1 (Ctrl+C to stop)")
        try:
            threading.Event().wait()
        except KeyboardInterrupt:
            pass
