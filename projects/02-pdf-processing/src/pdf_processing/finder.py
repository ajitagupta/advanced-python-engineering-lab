from pathlib import Path


def find_pdfs(folder: Path) -> list[Path]:
    """All PDF files in the folder and its subfolders, sorted by relative path."""
    pdfs = [p for p in folder.rglob("*") if p.is_file() and p.suffix.lower() == ".pdf"]
    return sorted(pdfs, key=lambda p: p.relative_to(folder).as_posix())
