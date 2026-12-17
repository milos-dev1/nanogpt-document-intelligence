# NanoGPT Document Intelligence

An educational, beginner-friendly application for asking questions about PDF and text documents with a NanoGPT-powered language model.

## What it teaches

- Extracting text from PDF and plain-text files
- Splitting documents into small, traceable chunks
- Retrieving relevant passages for a question
- Grounding model answers in retrieved context
- Showing page-level source references
- Building a small FastAPI web application

## Planned first version

1. Upload PDF, TXT, or Markdown files.
2. Ask questions about the uploaded documents.
3. Receive an answer with source snippets and page references.
4. Summarize a document.
5. Compare information across uploaded documents.

## Technology

- Python 3.11+
- FastAPI
- PyMuPDF for PDF text extraction
- NanoGPT API (OpenAI-compatible chat completions endpoint)
- A small in-memory retrieval layer for the educational first version
- pytest

The first version intentionally avoids a vector database and complex agent frameworks. The goal is to make each step understandable.

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -e "[dev]"
cp .env.example .env
# Add your NanoGPT API key to .env
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs for the interactive API documentation.

## Configuration

Set `NANOGPT_API_KEY` in `.env`. The default API base URL is `https://nano-gpt.com/api/v1`. You can override the URL and model with environment variables.

Never commit API keys or real private documents.

## Learning path

See [docs/](docs/) for the concepts and step-by-step build guide.