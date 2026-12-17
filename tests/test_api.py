from fastapi.testclient import TestClient
from app.main import app
from app.storage import store

client = TestClient(app)

def setup_function():
    store._documents.clear()

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

def test_upload_and_list_text_file():
    response = client.post("/api/documents", files={"file": ("guide.txt", b"FastAPI is a Python web framework.", "text/plain")})
    assert response.status_code == 200
    document_id = response.json()["id"]
    listed = client.get("/api/documents")
    assert listed.json()[0]["id"] == document_id

def test_unsupported_upload_is_rejected():
    response = client.post("/api/documents", files={"file": ("photo.png", b"fake image", "image/png")})
    assert response.status_code == 415
