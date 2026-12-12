from pathlib import Path

from pdf_processing.finder import find_pdfs


def test_finds_pdfs_in_subfolders_in_sorted_order(tmp_path: Path) -> None:
    for name in ["b.pdf", "a.pdf", "sub/c.PDF", "notes.txt"]:
        path = tmp_path / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"")
    found = [p.relative_to(tmp_path).as_posix() for p in find_pdfs(tmp_path)]
    assert found == ["a.pdf", "b.pdf", "sub/c.PDF"]


def test_empty_folder_gives_no_files(tmp_path: Path) -> None:
    assert find_pdfs(tmp_path) == []
