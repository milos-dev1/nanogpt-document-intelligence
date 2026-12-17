"""Extract PDF/text content and split it into source-traceable chunks."""
from pathlib import Path
import re
import fitz
from app.models import Chunk, Document

SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}

def split_text(text: str, chunk_size: int = 900, overlap: int = 120) -> list[str]:
    cleaned = re.sub(r"\\s+", " ", text).strip()
    if not cleaned:
        return []
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("chunk_size must be positive and overlap smaller than chunk_size")
    result, start = [], 0
    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))
        if end < len(cleaned):
            boundary = cleaned.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary
        piece = cleaned[start:end].strip()
        if piece:
            result.append(piece)
        if end >= len(cleaned):
            break
        start = max(end - overlap, start + 1)
    return result

def extract_pages(filename: str, data: bytes) -> list[tuple[int, str]]:
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError("Only PDF, TXT, and Markdown files are supported")
    if suffix == ".pdf":
        try:
            with fitz.open(stream=data, filetype="pdf") as pdf:
                return [(number, page.get_text("text")) for number, page in enumerate(pdf, start=1)]
        except Exception as exc:
            raise ValueError("The uploaded PDF could not be read") from exc
    try:
        return [(1, data.decode("utf-8-sig"))]
    except UnicodeDecodeError as exc:
        raise ValueError("Text files must use UTF-8 encoding") from exc

def build_document(filename: str, data: bytes) -> Document:
    document = Document(filename=Path(filename).name, chunks=[])
    for page, text in extract_pages(filename, data):
        for piece in split_text(text):
            document.chunks.append(Chunk(piece, document.id, document.filename, page))
    if not document.chunks:
        raise ValueError("No readable text was found in the uploaded document")
    return document
