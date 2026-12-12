import argparse
import sys
from pathlib import Path

from pdf_processing.extract import stream_all
from pdf_processing.models import FailedFile
from pdf_processing.writer import write_jsonl


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="pdf-extract",
        description="Write the text of every PDF page in a folder to JSON Lines.",
    )
    parser.add_argument("folder", type=Path, help="folder with PDF files")
    parser.add_argument("--output", type=Path, required=True, help="JSON Lines file")
    args = parser.parse_args(argv)

    if not args.folder.is_dir():
        print(f"error: {args.folder} is not a folder", file=sys.stderr)
        return 1

    failed: list[FailedFile] = []
    count = write_jsonl(stream_all(args.folder, failed), args.output)

    print(f"Wrote {count} pages to {args.output}")
    print(f"Failed files: {len(failed) or 'none'}")
    for item in failed:
        print(f"  {item.file}: {item.reason}")
    return 0
