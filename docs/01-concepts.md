# Chapter 1 — Document Intelligence and RAG Foundations

This chapter explains the ideas behind document question answering before we follow the Python implementation. The project is intentionally small: it shows how files become searchable evidence and how that evidence is passed to a language model.

## 1. What is document intelligence?

Document intelligence turns files into information that people can search, question, summarize, and compare. A language model does not automatically know the contents of a file uploaded to your application. Your software must extract the content, identify useful passages, and provide those passages to the model.

Typical input formats include PDFs, Word documents, spreadsheets, scanned images, and plain text. Different formats require different extraction tools. This starter supports text-based PDF, TXT, and Markdown files to keep the first implementation easy to understand.

## 2. The RAG pattern

Retrieval-Augmented Generation (RAG) combines a retrieval system with a language model:

1. **Ingest** — accept a document.
2. **Extract** — convert the file into text.
3. **Chunk** — split long text into manageable passages.
4. **Index** — store passages and metadata so they can be searched.
5. **Retrieve** — select passages related to the question.
6. **Generate** — send the question and selected passages to NanoGPT.
7. **Return sources** — show where the passages came from.

The language model is the generator. The retrieval system supplies external evidence at question time. This is different from fine-tuning: RAG does not change the model's weights.

## 3. Why not send the entire document?

A long document may contain hundreds of pages. Sending every page for every question is inefficient:
- It increases input tokens and provider cost.
- It increases latency.
- It may exceed the model's context window.
- Unrelated sections can distract the model from the answer.

Retrieval narrows the context to a small set of candidate passages. The quality of the final answer therefore depends on both retrieval quality and generation quality.

## 4. Chunking: choosing the unit of retrieval

A chunk is a smaller passage created from a larger document. The application stores each chunk with metadata such as filename, page number, and chunk index.

Why not split at arbitrary fixed positions? A boundary can fall in the middle of a sentence or idea. This starter uses overlapping chunks so that some text is repeated between neighboring passages.

| Setting | If too small | If too large |
|---|---|---|
| Chunk size | Context is lost; one answer may span several chunks | More irrelevant text is retrieved |
| Overlap | Little continuity between adjacent chunks | Duplicate content and larger index |
| Number of retrieved chunks | Important evidence may be missed | Prompt contains too much unrelated material |

The starter uses simple character-based chunking. Character counts are not model tokens. More advanced systems can split by paragraphs, headings, sentences, or tokenizer-aware token limits.

## 5. Retrieval: finding useful passages

The current Document Intelligence starter uses keyword retrieval. It tokenizes the question and each chunk, then scores a chunk based on matching query terms.

This is a transparent baseline:
- It is fast to understand.
- It does not require an embedding model or vector database.
- It works well for exact terms, names, and identifiers.

But keyword retrieval has a major weakness: it may miss synonyms and paraphrases. A question asking "Who leads the department?" may not match a passage that says "The department is managed by..." even though the meaning is related.

### Keyword search versus vector search

| Method | How it matches | Strength | Weakness |
|---|---|---|---|
| Keyword | Shared words and terms | Exact names and identifiers | Misses paraphrases |
| Vector | Similarity between embedding vectors | Semantic similarity | May miss exact rare terms |
| Hybrid | Combines lexical and semantic results | Broader coverage | More components to tune |

The larger NanoGPT RAG Starter demonstrates embeddings, ChromaDB, BM25, Reciprocal Rank Fusion, and optional reranking. This project starts with keywords so the retrieval logic is visible.

## 6. What is an embedding?

An embedding model converts text into a numeric vector. Texts with related meaning may have vectors that are close under a similarity measure.

For example, "car repair cost" and "vehicle maintenance price" may be semantically related even though they share few exact words.

A vector database stores these vectors and retrieves nearby ones. The embedding model and vector database are separate components:
- The embedding model creates the vector.
- The vector database stores and searches vectors.
- The language model reads the retrieved text and generates the answer.

This project does not need embeddings. That is a deliberate teaching choice, not an omission to hide.

## 7. Grounded generation and source references

The application builds a context block from retrieved passages and labels each passage with its filename and page. The prompt asks NanoGPT to answer using the supplied evidence and to say when the answer is absent.

The API returns source metadata separately from the generated answer. This is important: the application knows which passages it retrieved, while the model generates natural-language text. A model-generated citation should never be treated as proof that a source supports a claim.

RAG reduces the chance of unsupported answers, but it does not eliminate hallucinations. The retriever may select the wrong passage, or the model may misinterpret a correct passage. Inspect the source text when evaluating an answer.

## 8. The full request flow

    Upload
      |
      v
    Validate file and size
      |
      v
    Extract page text
      |
      v
    Split text into overlapping chunks
      |
      v
    Store chunks with source metadata
      |
      |                         User question
      |                               |
      |                               v
      |                         Keyword retrieval
      |                               |
      |                               v
      +----------------------> Selected passages
                                      |
                                      v
                              Prompt + question
                                      |
                                      v
                                  NanoGPT
                                      |
                                      v
                              Answer + source list

## 9. Important limitations

- **Scanned PDFs:** the text extractor cannot read text that exists only inside an image. OCR is not included.
- **Keyword retrieval:** synonyms and paraphrases may not match.
- **In-memory storage:** documents are cleared when the server process restarts.
- **Model dependence:** asking questions requires a configured NanoGPT API key and a compatible model.
- **Security:** this is a learning application, not a hardened multi-user document service. Public deployment needs authentication, authorization, quotas, malware scanning, persistent storage, and privacy controls.

## Check your understanding

1. How is RAG different from fine-tuning?
2. Why do we split a document into chunks?
3. Why does overlap help?
4. What kinds of questions are difficult for keyword retrieval?
5. Why should the application return source metadata separately from model-generated text?
6. What is the difference between an embedding model and a language model?

**Next:** Chapter 2 maps each concept to the implementation and explains how to build and test the application.
