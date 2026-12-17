"""Keyword retrieval: a transparent first step before vector search."""
import re
from collections import Counter
from app.models import Chunk

def tokens(text: str) -> list[str]:
    return re.findall(r"[a-zA-Z0-9]{2,}", text.lower())

def retrieve(question: str, chunks: list[Chunk], limit: int = 5) -> list[Chunk]:
    query_terms = set(tokens(question))
    if not query_terms or not chunks:
        return []
    term_frequency = [Counter(tokens(chunk.text)) for chunk in chunks]
    document_frequency = {term: sum(term in counts for counts in term_frequency) for term in query_terms}
    ranked = []
    for chunk, counts in zip(chunks, term_frequency):
        score = sum(counts[term] * (1 + 1 / (1 + document_frequency.get(term, 0))) for term in query_terms)
        if score:
            ranked.append((score, chunk))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [chunk for _, chunk in ranked[:limit]]
