from pathlib import Path

import pytest
from docx import Document

from backend.loader import load_document


def test_load_txt_document(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_text("Hello KnowledgeBase AI", encoding="utf-8")

    result = load_document(file_path)

    assert result["filename"] == "sample.txt"
    assert result["file_type"] == ".txt"
    assert result["text"] == "Hello KnowledgeBase AI"
    assert result["character_count"] == 22


def test_load_markdown_document(tmp_path):
    file_path = tmp_path / "sample.md"
    file_path.write_text("# KnowledgeBase AI", encoding="utf-8")

    result = load_document(file_path)

    assert result["file_type"] == ".md"
    assert result["text"] == "# KnowledgeBase AI"


def test_load_docx_document(tmp_path):
    file_path = tmp_path / "sample.docx"

    document = Document()
    document.add_paragraph("KnowledgeBase AI document")
    document.save(file_path)

    result = load_document(file_path)

    assert result["file_type"] == ".docx"
    assert result["text"] == "KnowledgeBase AI document"


def test_missing_document_raises_error(tmp_path):
    file_path = tmp_path / "missing.txt"

    with pytest.raises(FileNotFoundError):
        load_document(file_path)


def test_unsupported_file_format_raises_error(tmp_path):
    file_path = tmp_path / "sample.csv"
    file_path.write_text("name,age", encoding="utf-8")

    with pytest.raises(ValueError, match="Unsupported file format"):
        load_document(file_path)


def test_empty_document_raises_error(tmp_path):
    file_path = tmp_path / "empty.txt"
    file_path.write_text("", encoding="utf-8")

    with pytest.raises(ValueError, match="No readable text found"):
        load_document(file_path)


def test_filename_is_returned(tmp_path):
    file_path = tmp_path / "company_policy.txt"
    file_path.write_text("Company policy content", encoding="utf-8")

    result = load_document(file_path)

    assert result["filename"] == "company_policy.txt"


def test_pdf_page_numbers_are_preserved(tmp_path):
    import pymupdf

    file_path = tmp_path / "sample.pdf"

    pdf = pymupdf.open()
    page = pdf.new_page()
    page.insert_text((72, 72), "KnowledgeBase PDF content")
    pdf.save(file_path)
    pdf.close()

    result = load_document(file_path)

    assert "[Page 1]" in result["text"]
    assert "KnowledgeBase PDF content" in result["text"]
