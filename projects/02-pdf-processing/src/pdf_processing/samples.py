"""Create small PDF files for tests and benchmarks.

Uses fpdf2, which is a development dependency of the lab.
"""

from pathlib import Path

from fpdf import FPDF
from pypdf import PdfReader, PdfWriter


def make_pdf(path: Path, pages: list[str]) -> Path:
    """Create a PDF with one page per string. An empty string gives a blank page."""
    pdf = FPDF()
    pdf.set_font("Helvetica", size=12)
    for text in pages:
        pdf.add_page()
        if text:
            pdf.cell(text=text)
    path.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(path))
    return path


def encrypt_pdf(path: Path, user_password: str) -> Path:
    """Encrypt a PDF in place. An empty user password opens without asking."""
    writer = PdfWriter(clone_from=PdfReader(path))
    writer.encrypt(user_password=user_password, owner_password="owner")
    with path.open("wb") as file:
        writer.write(file)
    return path
