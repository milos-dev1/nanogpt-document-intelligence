# NanoGPT Document Intelligence

An educational FastAPI application for asking questions about PDF, TXT, and Markdown documents using NanoGPT. It teaches document extraction, chunking, keyword retrieval, grounded generation, and source references.

## What it does

1. Upload a PDF, TXT, or Markdown file.
2. Extract text (PDF text is retained with page numbers).
3. Split text into overlapping chunks.
4. Store chunks in a simple in-memory collection.
5. Retrieve passages using keyword overlap.
6. Send the question and selected passages to NanoGPT.
7. Return the answer with source filenames and page references.

## What you will learn

- Why document text must be extracted before a model can use it.
- How chunk size and overlap affect retrieval.
- How a simple keyword retriever works.
- Why source metadata should be owned by the application.
- How to separate ingestion, retrieval, generation, and the API.

## Architecture

    Upload -> Extract -> Chunk -> In-memory store
                                  |
    Question -> Keyword retrieval
                                  |
                                  v
                         Source-labelled context
                                  |
                                  v
                               NanoGPT
                                  |
                                  v
                         Answer + page sources

## Quick start

Use Python 3.10+.

    git clone https://github.com/milos-dev1/nanogpt-document-intelligence.git
    cd nanogpt-document-intelligence
    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e ".[dev]"
    cp .env.example .env

Set NANOGPT_API_KEY and, if needed, NANOGPT_MODEL / NANOGPT_BASE_URL in .env. Then run:

    uvicorn app.main:app --reload

Open http://127.0.0.1:8000. API documentation is available at http://127.0.0.1:8000/docs.

## Tests and learning guide

    pytest -q

Tests cover ingestion, chunking, retrieval, and API behavior. They do not require a live NanoGPT request.

- [Chapter 1 — Concepts and RAG Foundations](docs/01-concepts.md)
- [Chapter 2 — Build the Application](docs/02-build-guide.md)

## Limitations

Storage is in memory and is cleared when the server restarts. Keyword retrieval can miss synonyms and paraphrases. Scanned PDFs need OCR. This is a single-user educational demo, not a hardened multi-user document service. Add authentication, persistent storage, user isolation, quotas, and upload scanning before public deployment.
