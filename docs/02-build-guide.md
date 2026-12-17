# Chapter 2 — Build the application step by step

This chapter maps the concepts to the repository. Each milestone should be committed separately so a learner can inspect the project as it grows.

## Milestone 1: Project setup

- `pyproject.toml` defines Python dependencies and test configuration.
- `.env.example` documents the NanoGPT settings without exposing a real key.
- `app/config.py` reads environment variables and loads a local .env file.

Run:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Add your NanoGPT key to .env. Do not commit that file.

## Milestone 2: Represent documents

- `app/models.py` defines Document and Chunk.
- A Chunk carries its filename, document ID, and page number.
- `app/storage.py` keeps documents in a small in-memory dictionary.

The metadata is what later makes page-level source references possible.

## Milestone 3: Extract and split text

- `app/ingestion.py` uses PyMuPDF to read PDF pages.
- TXT and Markdown files are decoded as UTF-8.
- `split_text` creates overlapping pieces.
- `build_document` attaches each piece to the page it came from.

A scanned PDF may contain images without selectable text. This version reports that no readable text was found; OCR is a future extension.

## Milestone 4: Retrieve relevant passages

- `app/retrieval.py` tokenizes the question and chunks.
- It scores chunks using matching query terms.
- The highest-scoring passages are returned first.

This is the simplest useful retrieval baseline. It is intentionally easy to replace later with embeddings.

## Milestone 5: Ask NanoGPT

- `app/llm.py` calls the OpenAI-compatible chat completions endpoint.
- The API key is sent in the Authorization header.
- The system prompt asks the model to stay within the supplied evidence.

The default base URL is `https://nano-gpt.com/api/v1`. Configure the model name in .env if your NanoGPT account uses a different model identifier.

## Milestone 6: Expose the workflow

- `app/main.py` provides upload, list, delete, health, and ask endpoints.
- The root route serves a small HTML interface.
- The ask endpoint builds source-labelled context, calls NanoGPT, and returns source metadata.

Start the app:

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 and upload a text or PDF file. The interactive API documentation is at http://127.0.0.1:8000/docs.

## Milestone 7: Test the building blocks

The tests cover text splitting, ingestion, retrieval, health checks, and upload validation.

```bash
pytest
```

The model call is kept separate from ingestion and retrieval so those parts can be tested without an API key or network access.

## Request flow

```mermaid
flowchart TD
    A[Upload PDF or text] --> B[Extract text by page]
    B --> C[Split into overlapping chunks]
    C --> D[Store chunks with source metadata]
    E[User asks a question] --> F[Keyword retrieval]
    D --> F
    F --> G[Build source-labelled context]
    G --> H[NanoGPT chat completion]
    H --> I[Answer plus source pages]
```

## Suggested next learning improvements

1. Persist documents in SQLite so they survive restarts.
2. Add OCR for scanned PDFs.
3. Replace keyword search with embeddings and a vector index.
4. Add document selection in the browser interface.
5. Add authentication and per-user storage before any public deployment.
