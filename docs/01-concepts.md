# Chapter 1 — Concepts and foundations

## 1. What is document intelligence?

Document intelligence is the process of turning files into information people can search, question, summarize, and compare. A language model alone does not automatically know the contents of a file uploaded to your application. The application must extract the text and provide the relevant parts to the model.

## 2. The RAG pattern

This project uses a small Retrieval-Augmented Generation (RAG) pipeline:

1. **Ingest** — accept a PDF, TXT, or Markdown file.
2. **Extract** — read text from each PDF page, or from a text file.
3. **Chunk** — divide long text into smaller overlapping pieces.
4. **Retrieve** — find chunks whose words overlap with the user's question.
5. **Generate** — send the question and selected excerpts to NanoGPT.
6. **Cite** — return the filename and page number for each excerpt.

Retrieval is important because sending every page to a model is expensive, slow, and can exceed the model's context limit. Chunking also lets the application keep the origin of each passage.

## 3. Why chunks overlap

A sentence can begin near the end of one chunk and finish in the next. A small overlap gives the retriever a better chance of finding the complete idea. This starter uses character-based chunking so the algorithm is easy to inspect. Production systems often use token-aware or structure-aware chunking.

## 4. Retrieval in this starter

The retriever is deliberately a keyword baseline, not a semantic search engine. It scores chunks using query-term frequency and document frequency. This is transparent and needs no embedding model or vector database. Its weakness is that synonyms and paraphrases may not match. A later improvement can introduce embeddings and vector search.

## 5. Grounded generation and citations

The model prompt tells NanoGPT to answer only from supplied excerpts and to say when the documents do not contain enough information. The API also returns source metadata independently of the generated text. This is useful because citations should come from application data, not be invented by the model.

## 6. Limitations to understand

- The first version stores documents in memory; restarting the server clears them.
- Scanned PDFs need OCR, which is not included.
- Keyword retrieval misses semantic matches.
- The API key must be configured to ask questions.
- A real multi-user deployment needs authentication, persistent storage, per-user isolation, stronger upload controls, and operational monitoring.
