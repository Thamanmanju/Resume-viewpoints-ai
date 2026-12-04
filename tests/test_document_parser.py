from io import BytesIO

from docx import Document

from src.resume_insights.document_parser import extract_text


def test_extract_text_from_txt():
    assert "Python developer" in extract_text(b"Python developer", "resume.txt")


def test_extract_text_from_docx():
    stream = BytesIO()
    document = Document()
    document.add_paragraph("Candidate with Python experience")
    document.save(stream)
    result = extract_text(stream.getvalue(), "resume.docx")
    assert "Python experience" in result


def test_reject_empty_file():
    try:
        extract_text(b"", "resume.txt")
    except ValueError as exc:
        assert "empty" in str(exc).lower()
    else:
        raise AssertionError("Expected an empty-file validation error")


def test_reject_unsupported_file():
    try:
        extract_text(b"data", "resume.exe")
    except ValueError as exc:
        assert "unsupported" in str(exc).lower()
    else:
        raise AssertionError("Expected an unsupported-file error")
