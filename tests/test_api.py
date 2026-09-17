
import pytest

from pathlib import Path
from fastapi.testclient import TestClient

from backend import main, database


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    test_uploads = tmp_path / "uploads"
    test_uploads.mkdir()

    monkeypatch.setattr(database, "DB_PATH", test_db)
    monkeypatch.setattr(main.settings, "UPLOAD_DIR", test_uploads)

    database.initialize_database()

    return TestClient(main.app)


@pytest.fixture
def uploaded_document(client, monkeypatch):
    monkeypatch.setattr(
        main,
        "ingest_document",
        lambda path: {"filename": path.name, "chunks": 1}
    )

    response = client.post(
        "/documents/upload",
        files={"file": ("guide.txt", b"KnowledgeBase AI test content.", "text/plain")}
    )

    assert response.status_code == 200
    return response.json()["filename"] if "filename" in response.json() else response.json()["original_filename"]


def test_home(client):
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_upload_document(client, uploaded_document):
    assert uploaded_document.endswith("guide.txt")


def test_reject_unsupported_file(client):
    response = client.post(
        "/documents/upload",
        files={"file": ("guide.exe", b"invalid", "application/octet-stream")}
    )
    assert response.status_code == 400


def test_reject_empty_upload(client):
    response = client.post(
        "/documents/upload",
        files={"file": ("empty.txt", b"", "text/plain")}
    )
    assert response.status_code == 400


def test_list_documents(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )

    response = client.get("/documents")
    assert response.status_code == 200
    assert response.json()["documents"][0]["filename"] == uploaded_document


def test_preview_document(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "load_document",
        lambda path: {
            "filename": path.name,
            "file_type": ".txt",
            "character_count": 10,
            "text": "Test content"
        }
    )

    response = client.get(f"/documents/{uploaded_document}/preview")

    assert response.status_code == 200
    assert response.json()["content"] == "Test content"


def test_preview_missing_document(client):
    response = client.get("/documents/missing.txt/preview")
    assert response.status_code == 404


def test_create_chat(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )

    response = client.post(
        "/chats",
        json={"document_filename": uploaded_document}
    )

    assert response.status_code == 200
    assert response.json()["chat"]["document_filename"] == uploaded_document


def test_list_chats(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )

    created = client.post(
        "/chats",
        json={"document_filename": uploaded_document}
    )

    response = client.get("/chats")

    assert response.status_code == 200
    assert len(response.json()["chats"]) == 1
    assert response.json()["chats"][0]["id"] == created.json()["chat"]["id"]


def test_open_chat(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )

    created = client.post(
        "/chats",
        json={"document_filename": uploaded_document}
    )
    chat_id = created.json()["chat"]["id"]

    response = client.get(f"/chats/{chat_id}")

    assert response.status_code == 200
    assert response.json()["chat"]["id"] == chat_id
    assert response.json()["messages"] == []


def test_open_missing_chat(client):
    response = client.get("/chats/missing-id")
    assert response.status_code == 404


def test_rename_chat(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )

    created = client.post(
        "/chats",
        json={"document_filename": uploaded_document}
    )
    chat_id = created.json()["chat"]["id"]

    response = client.patch(
        f"/chats/{chat_id}",
        json={"title": "Project notes"}
    )

    assert response.status_code == 200
    assert response.json()["chat"]["title"] == "Project notes"


def test_reject_empty_chat_title(client):
    response = client.patch(
        "/chats/missing-id",
        json={"title": "   "}
    )
    assert response.status_code == 400


def test_reject_long_chat_title(client):
    response = client.patch(
        "/chats/missing-id",
        json={"title": "A" * 101}
    )
    assert response.status_code == 400


def test_delete_chat(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )

    created = client.post(
        "/chats",
        json={"document_filename": uploaded_document}
    )
    chat_id = created.json()["chat"]["id"]

    response = client.delete(f"/chats/{chat_id}")

    assert response.status_code == 200
    assert client.get(f"/chats/{chat_id}").status_code == 404


def test_send_chat_message(client, uploaded_document, monkeypatch):
    monkeypatch.setattr(
        main,
        "list_stored_documents",
        lambda: [{"filename": uploaded_document}]
    )
    monkeypatch.setattr(
        main,
        "run_rag_pipeline",
        lambda **kwargs: {
            "question": kwargs["question"],
            "answer": "The document contains test content.",
            "sources": [{"filename": uploaded_document, "chunk_index": 0}],
            "retrieved_chunks": 1
        }
    )

    created = client.post(
        "/chats",
        json={"document_filename": uploaded_document}
    )
    chat_id = created.json()["chat"]["id"]

    response = client.post(
        f"/chats/{chat_id}/messages",
        json={"question": "What is in this document?"}
    )

    assert response.status_code == 200
    assert response.json()["answer"] == "The document contains test content."

    opened = client.get(f"/chats/{chat_id}")
    assert len(opened.json()["messages"]) == 2


def test_reject_empty_question(client):
    response = client.post(
        "/chats/missing-id/messages",
        json={"question": "   "}
    )
    assert response.status_code == 400


def test_reject_invalid_top_k(client):
    response = client.post(
        "/chats/missing-id/messages",
        json={"question": "Question?", "top_k": 21}
    )
    assert response.status_code == 400


def test_reject_missing_chat_message(client):
    response = client.post(
        "/chats/missing-id/messages",
        json={"question": "Question?"}
    )
    assert response.status_code == 404
