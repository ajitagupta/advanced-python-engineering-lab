from pathlib import Path
from typing import Any, BinaryIO

import pytest
from pdf_processing.extract import extract_all, stream_all
from pdf_processing.models import FailedFile, PageRecord
from pdf_processing.samples import encrypt_pdf, make_pdf
from pypdf import PageObject


def test_text_of_every_page_is_extracted(tmp_path: Path) -> None:
    make_pdf(tmp_path / "invoice.pdf", ["Invoice 001", "Terms"])
    records, failed = extract_all(tmp_path)
    assert records == [
        PageRecord("invoice.pdf", 1, "Invoice 001"),
        PageRecord("invoice.pdf", 2, "Terms"),
    ]
    assert failed == []


def test_page_without_text_is_kept_empty(tmp_path: Path) -> None:
    make_pdf(tmp_path / "scan.pdf", ["Cover", ""])
    records, _ = extract_all(tmp_path)
    assert records[1] == PageRecord("scan.pdf", 2, "")


def test_corrupt_file_is_reported_and_others_continue(tmp_path: Path) -> None:
    (tmp_path / "a-broken.pdf").write_bytes(b"this is not a pdf")
    make_pdf(tmp_path / "b-good.pdf", ["Still here"])
    records, failed = extract_all(tmp_path)
    assert [r.file for r in records] == ["b-good.pdf"]
    assert [f.file for f in failed] == ["a-broken.pdf"]


def test_encrypted_with_empty_password_opens(tmp_path: Path) -> None:
    encrypt_pdf(make_pdf(tmp_path / "locked.pdf", ["Open me"]), user_password="")
    records, failed = extract_all(tmp_path)
    assert records == [PageRecord("locked.pdf", 1, "Open me")]
    assert failed == []


def test_encrypted_with_real_password_is_reported(tmp_path: Path) -> None:
    encrypt_pdf(make_pdf(tmp_path / "secret.pdf", ["Hidden"]), user_password="pw")
    records, failed = extract_all(tmp_path)
    assert records == []
    assert failed[0].file == "secret.pdf"
    assert "needs a password" in failed[0].reason


def test_files_in_subfolders_keep_their_relative_path(tmp_path: Path) -> None:
    make_pdf(tmp_path / "2026" / "report.pdf", ["Annual report"])
    records, _ = extract_all(tmp_path)
    assert records[0].file == "2026/report.pdf"


def test_streaming_gives_same_pages_as_baseline(tmp_path: Path) -> None:
    make_pdf(tmp_path / "a.pdf", ["One", "Two"])
    make_pdf(tmp_path / "sub" / "b.pdf", ["Three"])
    (tmp_path / "c.pdf").write_bytes(b"broken")
    records, failed = extract_all(tmp_path)
    streamed_failed: list[FailedFile] = []
    assert list(stream_all(tmp_path, streamed_failed)) == records
    assert streamed_failed == failed


def test_streaming_is_lazy(tmp_path: Path) -> None:
    make_pdf(tmp_path / "a.pdf", ["One", "Two"])
    pages = stream_all(tmp_path, [])
    assert next(pages) == PageRecord("a.pdf", 1, "One")


def test_failure_halfway_keeps_earlier_pages(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    make_pdf(tmp_path / "a.pdf", ["One", "Two", "Three"])
    real_extract = PageObject.extract_text
    calls = 0

    def break_on_third_page(page: PageObject) -> str:
        nonlocal calls
        calls += 1
        if calls == 3:
            raise ValueError("damaged page")
        return real_extract(page)

    monkeypatch.setattr(PageObject, "extract_text", break_on_third_page)
    failed: list[FailedFile] = []
    assert [r.page for r in stream_all(tmp_path, failed)] == [1, 2]
    assert failed == [
        FailedFile("a.pdf", "failed after page 2: ValueError: damaged page")
    ]


def test_every_file_is_closed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    make_pdf(tmp_path / "a.pdf", ["One"])
    (tmp_path / "b.pdf").write_bytes(b"broken")
    encrypt_pdf(make_pdf(tmp_path / "c.pdf", ["Secret"]), user_password="pw")
    opened: list[BinaryIO] = []
    real_open = Path.open

    def tracking_open(self: Path, *args: Any, **kwargs: Any) -> Any:
        file = real_open(self, *args, **kwargs)
        opened.append(file)
        return file

    monkeypatch.setattr(Path, "open", tracking_open)
    list(stream_all(tmp_path, []))
    assert len(opened) == 3
    assert all(file.closed for file in opened)
