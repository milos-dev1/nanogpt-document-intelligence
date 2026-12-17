"""Data structures for documents and their source-aware text chunks."""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

@dataclass
class Chunk:
    text: str
    document_id: str
    filename: str
    page: int

@dataclass
class Document:
    filename: str
    chunks: list[Chunk]
    id: str = field(default_factory=lambda: str(uuid4()))
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    @property
    def page_count(self) -> int:
        return len({chunk.page for chunk in self.chunks})
