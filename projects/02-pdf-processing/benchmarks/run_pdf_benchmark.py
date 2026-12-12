"""Compare peak memory and time: collect all pages first vs. streaming.

Run from the repository root:
    uv run python projects/02-pdf-processing/benchmarks/run_pdf_benchmark.py
"""

import platform
import random
import tempfile
import time
import tracemalloc
from collections.abc import Callable
from pathlib import Path

from pdf_processing.extract import extract_all, stream_all
from pdf_processing.models import FailedFile
from pdf_processing.samples import make_pdf
from pdf_processing.writer import write_jsonl

FILE_COUNTS = (10, 100, 500)
PAGES_PER_FILE = 10
WORDS_PER_PAGE = 300
WORDS = "invoice total amount customer order delivery payment account report".split()


def create_pdfs(folder: Path, count: int, seed: int = 42) -> None:
    rng = random.Random(seed)
    for number in range(count):
        pages = [
            " ".join(rng.choice(WORDS) for _ in range(WORDS_PER_PAGE))
            for _ in range(PAGES_PER_FILE)
        ]
        make_pdf(folder / f"doc-{number:04d}.pdf", pages)


def eager(folder: Path, output: Path) -> None:
    records, _ = extract_all(folder)
    write_jsonl(records, output)


def streaming(folder: Path, output: Path) -> None:
    failed: list[FailedFile] = []
    write_jsonl(stream_all(folder, failed), output)


def measure(
    run: Callable[[Path, Path], None], folder: Path, output: Path
) -> tuple[float, float]:
    """Return (seconds, peak MiB). Time and memory are measured in separate runs."""
    start = time.perf_counter()
    run(folder, output)
    seconds = time.perf_counter() - start

    tracemalloc.start()
    run(folder, output)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return seconds, peak / 1024 / 1024


def main() -> None:
    print(f"Python {platform.python_version()} on {platform.system()}")
    print(f"{PAGES_PER_FILE} pages per file, about {WORDS_PER_PAGE} words per page")
    print()
    columns = [
        "Files",
        "Pages",
        "Collect first (MiB)",
        "Streaming (MiB)",
        "Collect first (s)",
        "Streaming (s)",
    ]
    print("| " + " | ".join(columns) + " |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: |")
    for count in FILE_COUNTS:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "pdfs"
            create_pdfs(folder, count)
            eager_out, stream_out = (
                Path(tmp) / "eager.jsonl",
                Path(tmp) / "stream.jsonl",
            )
            # Warm-up: read every file once, so both versions start with the
            # same disk cache.
            eager(folder, eager_out)
            streaming(folder, stream_out)
            eager_s, eager_mib = measure(eager, folder, eager_out)
            stream_s, stream_mib = measure(streaming, folder, stream_out)
            if eager_out.read_bytes() != stream_out.read_bytes():
                raise SystemExit("The two versions wrote different output")
            pages = count * PAGES_PER_FILE
            print(
                f"| {count} | {pages:,} | {eager_mib:.1f} | {stream_mib:.1f} "
                f"| {eager_s:.1f} | {stream_s:.1f} |"
            )


if __name__ == "__main__":
    main()
