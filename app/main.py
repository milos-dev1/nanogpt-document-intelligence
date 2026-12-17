"""HTTP API and tiny browser interface for the document Q&A demo."""
import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from app import config
from app.ingestion import SUPPORTED_EXTENSIONS, build_document
from app.llm import ModelNotConfiguredError, answer_question
from app.retrieval import retrieve
from app.storage import store

app = FastAPI(title="NanoGPT Document Intelligence", version="0.1.0")

class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)
    document_ids: list[str] | None = None
    mode: str = "answer"

@app.get("/", response_class=HTMLResponse)
async def home():
    return '''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Document Intelligence</title>
<style>body{font:16px system-ui;max-width:850px;margin:40px auto;padding:0 18px;color:#20242a}h1{margin-bottom:4px}p{color:#596273}.panel{border:1px solid #d8dde5;border-radius:12px;padding:18px;margin:18px 0}input,textarea,button{font:inherit;padding:10px;border:1px solid #c7ced8;border-radius:8px}textarea{width:calc(100% - 22px);min-height:90px}button{background:#20242a;color:white;cursor:pointer}#answer{white-space:pre-wrap;line-height:1.5}.muted{font-size:13px;color:#687386}</style></head><body>
<h1>Document Intelligence</h1><p>Upload a document, ask a question, and inspect the sources behind the answer.</p>
<div class="panel"><h2>1. Upload</h2><input id="file" type="file" accept=".pdf,.txt,.md"> <button onclick="uploadFile()">Upload</button><p id="status" class="muted"></p><ul id="docs"></ul></div>
<div class="panel"><h2>2. Ask a question</h2><textarea id="question" placeholder="What are the main points in this document?"></textarea><p><button onclick="ask()">Ask NanoGPT</button></p><div id="answer"></div><p id="sources" class="muted"></p></div>
<p class="muted">Demo storage is temporary: documents are cleared when the server restarts.</p>
<script>
async function refresh(){let r=await fetch('/api/documents'),ds=await r.json();let list=document.querySelector('#docs');list.innerHTML=ds.map(d=>'<li>'+safe(d.filename)+' ('+d.page_count+' pages) <button data-id="'+d.id+'">Remove</button></li>').join('');list.querySelectorAll('button').forEach(b=>b.addEventListener('click',()=>removeDoc(b.dataset.id)))}
function safe(s){return s.replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]))}
async function uploadFile(){let f=document.querySelector('#file').files[0];if(!f)return;let fd=new FormData();fd.append('file',f);let r=await fetch('/api/documents',{method:'POST',body:fd}),b=await r.json();document.querySelector('#status').textContent=r.ok?'Uploaded '+b.filename:(b.detail||'Upload failed');if(r.ok)refresh()}
async function removeDoc(id){await fetch('/api/documents/'+id,{method:'DELETE'});refresh()}
async function ask(){let a=document.querySelector('#answer');a.textContent='Working...';let r=await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:document.querySelector('#question').value})}),b=await r.json();a.textContent=r.ok?b.answer:(b.detail||'Request failed');document.querySelector('#sources').textContent=r.ok?'Sources: '+b.sources.map(s=>s.filename+' — page '+s.page).join('; '):''}
refresh();</script></body></html>'''

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...)):
    filename = file.filename or "upload"
    if not any(filename.lower().endswith(ext) for ext in SUPPORTED_EXTENSIONS):
        raise HTTPException(status_code=415, detail="Only PDF, TXT, and Markdown files are supported")
    data = await file.read(config.MAX_UPLOAD_BYTES + 1)
    if len(data) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="File is larger than the upload limit")
    try:
        document = build_document(filename, data)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    store.add(document)
    return {"id": document.id, "filename": document.filename,
            "page_count": document.page_count, "chunk_count": len(document.chunks)}

@app.get("/api/documents")
async def list_documents():
    return [{"id": d.id, "filename": d.filename, "page_count": d.page_count,
             "chunk_count": len(d.chunks), "created_at": d.created_at} for d in store.list()]

@app.delete("/api/documents/{document_id}")
async def delete_document(document_id: str):
    if not store.delete(document_id):
        raise HTTPException(status_code=404, detail="Document not found")
    return {"deleted": True}

@app.post("/api/ask")
async def ask(request: AskRequest):
    documents = store.list()
    if request.document_ids is not None:
        documents = [d for d in documents if d.id in request.document_ids]
    chunks = [chunk for doc in documents for chunk in doc.chunks]
    if not chunks:
        raise HTTPException(status_code=400, detail="Upload a document before asking a question")
    matches = retrieve(request.question, chunks)
    if not matches:
        raise HTTPException(status_code=400, detail="No relevant text was found for this question")
    context, sources = [], []
    for index, chunk in enumerate(matches, start=1):
        context.append(f"[Source {index}] File: {chunk.filename}, page: {chunk.page}\n{chunk.text}")
        sources.append({"filename": chunk.filename, "page": chunk.page, "excerpt": chunk.text[:240]})
    instruction = "Provide a concise summary of the supplied excerpts." if request.mode == "summary" else ""
    try:
        answer = await answer_question(request.question, "\n\n".join(context), instruction)
    except ModelNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail=f"NanoGPT API returned HTTP {exc.response.status_code}") from exc
    except (httpx.HTTPError, RuntimeError) as exc:
        raise HTTPException(status_code=502, detail=f"NanoGPT request failed: {exc}") from exc
    return {"answer": answer, "sources": sources}
