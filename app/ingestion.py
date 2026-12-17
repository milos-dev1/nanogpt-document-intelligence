"""Extract PDF/text content and split it into source-traceable chunks.

The functions in this module do not call the language model. Keeping file
parsing separate from retrieval and generation makes ingestion easy to test.
"""

from pathlib import Path
import re

import fitz

from app.models import Chunk, Document


SUPPORTED_EXTENSIONS = {".pdf", ".txt", ".md"}


def split_text(
    text: str, chunk_size: int = 900, overlap: int = 120
) -> list[str]:
    """Split text into overlapping character windows near word boundaries.

    Character-based chunking is intentionally simple for this tutorial. It is
    not the same as token-based chunking: one character does not equal one
    model token. The overlap helps preserve context across adjacent chunks.
    """
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned:
        return []

    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "chunk_size must be positive and overlap smaller than chunk_size"
        )

    chunks: list[str] = []
    start = 0

    while start < len(cleaned):
        end = min(start + chunk_size, len(cleaned))

        # Prefer a nearby space so we do not split a word unnecessarily.
        # The lower bound prevents choosing a boundary too far from the target.
        if end < len(cleaned):
            boundary = cleaned.rfind(" ", start + chunk_size // 2, end)
            if boundary > start:
                end = boundary

        piece = cleaned[start:end].strip()
        if piece:
            chunks.append(piece)

        if end >= len(cleaned):
            break

        # Move backward by the overlap amount so neighboring chunks share text.
        # start + 1 guarantees progress even if the chosen boundary is unusual.
        start = max(end - overlap, start + 1)

    return chunks


def extract_pages(filename: str, data: bytes) -> list[tuple[int, str]]:
    """Extract page text from PDF or one logical page from a text file."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED_EXTENSIONS:
        raise ValueError(
            "Only PDF, TXT, and Markdown files are supported"
        )

    if suffix == ".pdf":
        try:
            with fitz.open(stream=data, filetype="pdf") as pdf:
                return [
                    (page_number, page.get_text("text"))
                    for page_number, page in enumerate(pdf, start=1)
                ]
        except Exception as exc:
            # Normalize parser errors so the API can return a clear client error.
            raise ValueError("The uploaded PDF could not be read") from exc

    try:
        # utf-8-sig also removes a UTF-8 byte-order mark when one is present.
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError("Text files must use UTF-8 encoding") from exc

    return [(1, text)]


def build_document(filename: str, data: bytes) -> Document:
    """Create a document and attach each chunk to its original page."""
    document = Document(filename=Path(filename).name, chunks=[])

    for page_number, page_text in extract_pages(filename, data):
        for piece in split_text(page_text):
            document.chunks.append(
                Chunk(
                    piece,
                    document.id,
                    document.filename,
                    page_number,
                )
            )

    if not document.chunks:
        raise ValueError("No readable text was found in the uploaded document")

    return document
