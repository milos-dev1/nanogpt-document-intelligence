from app.ingestion import build_document, split_text

def test_split_text_covers_start_and_end():
    text = " ".join(f"word{i}" for i in range(300))
    pieces = split_text(text, chunk_size=120, overlap=20)
    assert len(pieces) > 1
    assert "word0" in pieces[0]
    assert "word299" in pieces[-1]

def test_text_document_has_page_one():
    doc = build_document("notes.txt", b"Important project notes for the team.")
    assert doc.filename == "notes.txt"
    assert doc.page_count == 1
    assert doc.chunks[0].page == 1

def test_unsupported_file_is_rejected():
    try:
        build_document("photo.png", b"not a document")
        assert False, "Expected ValueError"
    except ValueError as exc:
        assert "Only PDF" in str(exc)
