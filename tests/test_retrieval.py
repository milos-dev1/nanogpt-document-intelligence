from app.models import Chunk
from app.retrieval import retrieve

def test_matching_chunk_is_ranked_first():
    chunks = [Chunk("PostgreSQL stores relational project data.", "1", "db.txt", 1), Chunk("The weather is sunny.", "2", "weather.txt", 1)]
    result = retrieve("How does the project store relational data?", chunks)
    assert result[0].filename == "db.txt"

def test_empty_query_returns_no_results():
    assert retrieve("!!!", [], limit=3) == []
