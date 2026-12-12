from collections.abc import Iterator
from pathlib import Path

from pypdf import PdfReader

from pdf_processing.finder import find_pdfs
from pdf_processing.models import FailedFile, PageRecord


class EncryptedPdfError(Exception):
    """The PDF needs a password that is not empty."""


def iter_pages(path: Path, name: str) -> Iterator[PageRecord]:
    """Yield the pages of one PDF one at a time. The file stays open until done."""
    with path.open("rb") as file:
        reader = PdfReader(file)
        if reader.is_encrypted and not reader.decrypt(""):
            raise EncryptedPdfError("needs a password")
        for number, page in enumerate(reader.pages, start=1):
            yield PageRecord(name, number, page.extract_text() or "")


def describe(error: Exception, pages_done: int) -> str:
    reason = f"{type(error).__name__}: {error}"
    return f"failed after page {pages_done}: {reason}" if pages_done else reason


def extract_all(folder: Path) -> tuple[list[PageRecord], list[FailedFile]]:
    """Baseline: collect the pages of every PDF in one list before returning."""
    records: list[PageRecord] = []
    failed: list[FailedFile] = []
    for path in find_pdfs(folder):
        name = path.relative_to(folder).as_posix()
        pages: list[PageRecord] = []
        try:
            for record in iter_pages(path, name):
                pages.append(record)
        except Exception as error:
            failed.append(FailedFile(name, describe(error, len(pages))))
        records.extend(pages)
    return records, failed


def stream_all(folder: Path, failed: list[FailedFile]) -> Iterator[PageRecord]:
    """Streaming: yield pages one at a time. Failed files are added to `failed`."""
    for path in find_pdfs(folder):
        name = path.relative_to(folder).as_posix()
        pages_done = 0
        try:
            for record in iter_pages(path, name):
                yield record
                pages_done += 1
        except Exception as error:
            failed.append(FailedFile(name, describe(error, pages_done)))
