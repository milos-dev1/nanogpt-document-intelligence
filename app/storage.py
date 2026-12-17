"""In-memory store for the educational first version; data resets on restart."""
from app.models import Document

class DocumentStore:
    def __init__(self):
        self._documents: dict[str, Document] = {}

    def add(self, document: Document) -> None:
        self._documents[document.id] = document

    def get(self, document_id: str) -> Document | None:
        return self._documents.get(document_id)

    def list(self) -> list[Document]:
        return list(self._documents.values())

    def delete(self, document_id: str) -> bool:
        return self._documents.pop(document_id, None) is not None

    def all_chunks(self):
        return [chunk for doc in self._documents.values() for chunk in doc.chunks]

store = DocumentStore()
