import json
from pathlib import Path

import pytest
from pdf_processing.cli import main
from pdf_processing.samples import make_pdf


def test_writes_pages_and_reports_failures(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    folder = tmp_path / "pdfs"
    make_pdf(folder / "a.pdf", ["Hello", "World"])
    (folder / "b.pdf").write_bytes(b"broken")
    output = tmp_path / "pages.jsonl"

    assert main([str(folder), "--output", str(output)]) == 0

    lines = output.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line)["text"] for line in lines] == ["Hello", "World"]
    printed = capsys.readouterr().out
    assert "Wrote 2 pages" in printed
    assert "b.pdf:" in printed


def test_missing_folder_gives_error_code(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    code = main([str(tmp_path / "nope"), "--output", str(tmp_path / "out.jsonl")])
    assert code == 1
    assert "is not a folder" in capsys.readouterr().err


def test_empty_folder_writes_empty_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    output = tmp_path / "pages.jsonl"
    assert main([str(tmp_path), "--output", str(output)]) == 0
    assert output.read_text(encoding="utf-8") == ""
    assert "Wrote 0 pages" in capsys.readouterr().out
