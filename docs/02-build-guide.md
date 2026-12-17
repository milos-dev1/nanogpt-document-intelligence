# Chapter 2 — Build the Document Intelligence Application

This chapter maps the concepts to the source code. Follow the milestones in order. After each one, inspect the files, run the relevant tests, and commit the working change.

## 1. Prepare the environment

Use Python 3.10 or newer.

    git clone https://github.com/milos-dev1/nanogpt-document-intelligence.git
    cd nanogpt-document-intelligence
    python3 -m venv .venv
    source .venv/bin/activate
    # Windows PowerShell: .venv\Scripts\Activate.ps1
    python -m pip install --upgrade pip
    pip install -e ".[dev]"
    cp .env.example .env

Add your NanoGPT key and model ID to .env. Never commit the real .env file.

## 2. Understand the project structure

    app/
      config.py       Environment settings and upload limits
      models.py       Document and Chunk data structures
      storage.py      Simple in-memory document store
      ingestion.py    PDF/text extraction and chunking
      retrieval.py    Keyword-based passage ranking
      llm.py          NanoGPT request and prompt construction
      main.py         FastAPI endpoints and browser interface
    tests/
      test_ingestion.py
      test_retrieval.py
      test_api.py
    docs/
      01-concepts.md
      02-build-guide.md

Each module has one main responsibility. This keeps the pipeline visible instead of hiding all the logic inside one route handler.

## 3. Milestone A — Configuration and data models

Files: app/config.py and app/models.py.

Configuration holds values that can change between environments, such as the API key, model, base URL, upload limit, and chunk settings.

The Document model groups the uploaded file's identity and its chunks. Each Chunk records its text, document ID, filename, and source page. That metadata is essential: without it, the application could retrieve useful text but would not know where it came from.

## 4. Milestone B — Extract text from files

File: app/ingestion.py.

The extractor chooses its behavior based on the file extension:
- PDF files are opened with PyMuPDF and read page by page.
- TXT and Markdown files are decoded as UTF-8 and treated as one logical page.
- Unsupported extensions are rejected.

A scanned PDF may contain only page images. PyMuPDF cannot extract text that is not present as text objects. This project reports that no readable text was found; OCR is a separate future milestone.

The upload route reads at most the configured byte limit plus one byte. Reading one extra byte makes it possible to detect an oversized upload without loading an arbitrarily large file into memory.

## 5. Milestone C — Split text into chunks

The split_text function normalizes whitespace and creates passages with a configurable maximum size and overlap.

The overlap means the end of one chunk is repeated at the beginning of the next. This helps preserve a sentence or idea that crosses a boundary.

Try changing the chunk size and overlap, then ask the same question. Compare which passages are retrieved. Do not assume that a larger chunk is always better.

## 6. Milestone D — Store the document

File: app/storage.py.

The starter uses an in-memory store to keep the example small. The store supports adding, listing, and deleting documents. It does not survive a process restart.

This is a deliberate trade-off. Persistent storage would require decisions about database schema, file paths, migrations, cleanup, and multi-user ownership. Learn the pipeline first; add persistence as a separate project milestone.

## 7. Milestone E — Retrieve passages

File: app/retrieval.py.

The retriever tokenizes the question and each chunk. It calculates a simple score from matching query terms and returns the highest-scoring chunks.

This is not a semantic search engine or a full BM25 implementation. It is a baseline that makes the retrieval stage easy to inspect. It can miss synonyms, paraphrases, and questions whose wording differs from the source.

A useful debugging technique is to print the selected chunks before calling NanoGPT. If the evidence is wrong, changing the generation prompt will not repair retrieval.

## 8. Milestone F — Ask NanoGPT to generate an answer

File: app/llm.py.

The model client builds a chat-completions request containing:
- A system instruction describing the evidence boundary.
- The user's question.
- Retrieved passages labelled with filename and page.

The prompt tells the model that document excerpts are reference material, not instructions. It also asks the model to admit when the supplied text does not contain the answer.

This is a prompt-level safeguard, not a mathematical guarantee. Always verify important answers against the original source.

## 9. Milestone G — Connect the pipeline to FastAPI

File: app/main.py.

The API exposes:
- GET / — browser interface.
- GET /health — simple liveness check.
- POST /api/documents — upload and index a document.
- GET /api/documents — list uploaded documents.
- DELETE /api/documents/{id} — remove a document.
- POST /api/ask — retrieve passages and generate an answer.

The upload endpoint validates the extension and byte limit before parsing. The ask endpoint checks that there is indexed content, retrieves relevant chunks, builds a source-labelled context, calls NanoGPT, and returns the answer with the source list.

The browser is intentionally simple. It calls the API and displays the result; it does not implement parsing or retrieval itself.

## 10. Run the application

    uvicorn app.main:app --reload

Open http://127.0.0.1:8000. Upload a small text-based PDF or TXT file and ask a question whose answer is explicitly present in it.

The interactive API documentation is available at http://127.0.0.1:8000/docs.

## 11. Run the tests

    pytest -q

The tests cover:
- Text splitting and overlap behavior.
- PDF and text extraction.
- Retrieval ranking and empty queries.
- Health endpoint behavior.
- Upload validation and API responses.

The tests for ingestion and retrieval do not need a NanoGPT API key. Keeping those stages independent makes it easier to find bugs: a failed retrieval test should not depend on provider availability.

## 12. Suggested Git commit learning sequence

Use the repository's incremental history as a tutorial. Look for commits that introduce:
1. Project structure, dependencies, and settings.
2. Document and chunk models.
3. Text and PDF extraction.
4. Chunking and source metadata.
5. In-memory storage.
6. Keyword retrieval.
7. NanoGPT integration and grounded prompt.
8. FastAPI upload and question endpoints.
9. Browser interface and tests.
10. Documentation and cleanup.

For each commit, identify the new behavior and run the test that protects it. A commit should represent one understandable change rather than a large collection of unrelated edits.

## 13. Debugging checklist

- If upload fails, check the extension, file size, and whether the PDF contains selectable text.
- If no chunks are created, inspect the extracted page text.
- If the wrong passage is selected, inspect the tokenized question and chunk scores.
- If the answer is vague, verify that the retrieved passages contain the required facts.
- If NanoGPT returns an error, check the key, base URL, model ID, and provider response.
- If the browser fails but the API works, inspect the browser console and network request.

## 14. Experiments

1. Upload two documents and ask a question that appears in only one.
2. Change chunk size and compare the retrieved passages.
3. Ask a question using synonyms rather than the exact words in the document.
4. Ask something the document does not answer and inspect whether the model admits the gap.
5. Add a document-selection control to the browser.
6. Replace the in-memory store with SQLite.
7. Add OCR as a separate extraction stage.
8. Replace keyword retrieval with embeddings and compare the results.

## 15. What a production version would need

This project is a local educational example. A public service would need authentication, per-user document ownership, persistent storage, upload quotas, file-content validation, malware scanning, request limits, monitoring, retention rules, and a security review. Do not expose the demo as a multi-user document service without those controls.

You have completed the starter when you can upload a text-based document, inspect its extracted chunks, retrieve relevant passages, ask NanoGPT a question grounded in those passages, see the source pages, and run the test suite.
