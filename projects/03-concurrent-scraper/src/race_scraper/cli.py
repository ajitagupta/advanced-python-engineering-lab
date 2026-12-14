import argparse
import asyncio
import json
import sys
from dataclasses import asdict
from pathlib import Path

import httpx

from race_scraper.fetch_async import fetch_all_async
from race_scraper.models import FailedUrl, RaceResult
from race_scraper.urls import split_duplicates


async def scrape(
    urls: list[str], limit: int, timeout: float
) -> tuple[list[RaceResult], list[FailedUrl]]:
    async with httpx.AsyncClient(timeout=timeout) as client:
        return await fetch_all_async(client, urls, limit)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="race-scraper",
        description="Fetch race results from a list of URLs, several at a time.",
    )
    parser.add_argument("urls", type=Path, help="text file with one URL per line")
    parser.add_argument("--output", type=Path, required=True, help="JSON Lines file")
    parser.add_argument("--limit", type=int, default=10, help="requests at once")
    parser.add_argument("--timeout", type=float, default=5.0, help="seconds per page")
    args = parser.parse_args(argv)
    if args.limit < 1:
        parser.error("--limit must be at least 1")  # 0 would wait forever
    if args.timeout <= 0:
        parser.error("--timeout must be more than 0")

    try:
        lines = args.urls.read_text(encoding="utf-8").splitlines()
    except OSError as error:
        print(f"error: {error}", file=sys.stderr)
        return 1

    urls, repeats = split_duplicates([line.strip() for line in lines if line.strip()])
    results, failed = asyncio.run(scrape(urls, args.limit, args.timeout))

    with args.output.open("w", encoding="utf-8", newline="\n") as file:
        for result in results:
            file.write(json.dumps(asdict(result), ensure_ascii=False) + "\n")

    print(f"Wrote {len(results)} results to {args.output}")
    print(f"Duplicate URLs skipped: {len(repeats) or 'none'}")
    print(f"Failed pages: {len(failed) or 'none'}")
    for item in failed:
        print(f"  {item.url}: {item.reason}")
    return 0
