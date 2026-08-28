
from pathlib import Path

import fitz  # PyMuPDF
from docx import Document


SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".txt", ".md"}


def load_pdf(file_path: Path) -> str:
    """Extract text from a PDF document."""

    text_parts = []

    with fitz.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            page_text = page.get_text("text")

            if page_text.strip():
                text_parts.append(
                    f"[Page {page_number}]\n{page_text}"
                )

    return "\n\n".join(text_parts)


def load_docx(file_path: Path) -> str:
    """Extract text from a Word document."""

    document = Document(file_path)

    paragraphs = [
        paragraph.text
        for paragraph in document.paragraphs
        if paragraph.text.strip()
    ]

    return "\n\n".join(paragraphs)


def load_text(file_path: Path) -> str:
    """Extract text from TXT or Markdown files."""

    return file_path.read_text(encoding="utf-8")


def load_document(file_path: str | Path) -> dict:
    """Load a supported document and return its extracted content."""

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"Document not found: {file_path}"
        )

    extension = file_path.suffix.lower()

    if extension not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    if extension == ".pdf":
        text = load_pdf(file_path)

    elif extension == ".docx":
        text = load_docx(file_path)

    else:
        text = load_text(file_path)

    if not text.strip():
        raise ValueError(
            "No readable text found in this document."
        )

    return {
        "filename": file_path.name,
        "file_type": extension,
        "text": text.strip(),
        "character_count": len(text.strip())
    }
