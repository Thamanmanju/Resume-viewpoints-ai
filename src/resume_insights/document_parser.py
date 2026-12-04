from io import BytesIO
from pathlib import Path

from docx import Document
from pypdf import PdfReader

MAX_FILE_SIZE_BYTES = 10 * 1024 * 1024


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Extract text from a PDF, DOCX, or TXT file without saving it to disk."""
    if not file_bytes:
        raise ValueError("The uploaded file is empty.")

    if len(file_bytes) > MAX_FILE_SIZE_BYTES:
        raise ValueError("The file is larger than 10 MB. Please upload a smaller file.")

    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        try:
            reader = PdfReader(BytesIO(file_bytes))
            if reader.is_encrypted:
                raise ValueError("This PDF is password-protected. Upload an unlocked PDF.")
            return "\n".join(page.extract_text() or "" for page in reader.pages)

        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("Could not read this PDF. Check that it is a valid PDF file.") from exc

    if extension == ".docx":
        try:
            document = Document(BytesIO(file_bytes))
            paragraphs = [paragraph.text for paragraph in document.paragraphs]
            for table in document.tables:
                for row in table.rows:
                    paragraphs.append(" | ".join(cell.text for cell in row.cells))
            return "\n".join(paragraphs)
        except Exception as exc:
            raise ValueError("Could not read this Word document. Check that it is a valid .docx file.") from exc

    if extension == ".txt":
        try:
            return file_bytes.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise ValueError("The text file must use UTF-8 encoding.") from exc

    raise ValueError("Unsupported file type. Please upload PDF, DOCX, or TXT.")
