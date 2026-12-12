import json
from collections.abc import Iterable
from dataclasses import asdict
from pathlib import Path

from pdf_processing.models import PageRecord


def write_jsonl(records: Iterable[PageRecord], path: Path) -> int:
    """Write one JSON object per line. Returns the number of records written."""
    count = 0
    with path.open("w", encoding="utf-8", newline="\n") as file:
        for record in records:
            file.write(json.dumps(asdict(record), ensure_ascii=False) + "\n")
            count += 1
    return count
