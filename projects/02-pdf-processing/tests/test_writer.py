import json
from pathlib import Path

from pdf_processing.models import PageRecord
from pdf_processing.writer import write_jsonl


def test_each_line_is_one_json_record(tmp_path: Path) -> None:
    path = tmp_path / "pages.jsonl"
    records = [PageRecord("a.pdf", 1, "Zürich"), PageRecord("a.pdf", 2, "")]
    assert write_jsonl(records, path) == 2
    lines = path.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line) for line in lines] == [
        {"file": "a.pdf", "page": 1, "text": "Zürich"},
        {"file": "a.pdf", "page": 2, "text": ""},
    ]


def test_umlauts_are_written_as_text(tmp_path: Path) -> None:
    path = tmp_path / "pages.jsonl"
    write_jsonl([PageRecord("a.pdf", 1, "Zürich")], path)
    assert "Zürich" in path.read_text(encoding="utf-8")
