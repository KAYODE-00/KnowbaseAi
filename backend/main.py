
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import settings
from backend.loader import load_document
from backend.ingestion import ingest_document
from backend.rag_pipeline import run_rag_pipeline
from backend.vector_store import (
    list_stored_documents,
    delete_document
)
from backend.database import (
    initialize_database,
    create_chat,
    get_chat,
    list_chats,
    rename_chat,
    delete_chat,
    save_message,
    get_chat_messages
)


app = FastAPI(
    title="KnowledgeBase AI API",
    description="Document intelligence and isolated AI conversations.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
initialize_database()


class ChatCreateRequest(BaseModel):
    document_filename: str


class ChatRenameRequest(BaseModel):
    title: str


class ChatMessageRequest(BaseModel):
    question: str
    top_k: int = 5


def get_uploaded_file(filename: str) -> Path:
    safe_filename = Path(filename).name

    if safe_filename != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = settings.UPLOAD_DIR / safe_filename

    if not file_path.is_file():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return file_path


@app.get("/")
def home():
    return {
        "message": "KnowledgeBase AI API is running",
        "status": "online"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "KnowledgeBase AI"
    }


# DOCUMENT ENDPOINTS

@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided."
        )

    original_name = Path(file.filename).name

    if original_name != file.filename or original_name in {".", ".."}:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    extension = Path(original_name).suffix.lower()
    allowed_extensions = {".pdf", ".docx", ".txt", ".md"}

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format."
        )

    max_size = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024
    content = await file.read(max_size + 1)

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 20 MB upload limit."
        )

    stored_name = f"{uuid.uuid4().hex}_{original_name}"
    file_path = settings.UPLOAD_DIR / stored_name

    try:
        file_path.write_bytes(content)
        result = ingest_document(file_path)

        return {
            "message": "Document uploaded successfully.",
            "original_filename": original_name,
            **result
        }

    except Exception:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail="Document processing failed. Please try again."
        )

    finally:
        await file.close()


@app.get("/documents")
def get_documents():
    return {"documents": list_stored_documents()}


@app.get("/documents/{filename}/preview")
def preview_document(filename: str):
    file_path = get_uploaded_file(filename)

    try:
        document = load_document(file_path)

        return {
            "filename": document["filename"],
            "file_type": document["file_type"],
            "character_count": document["character_count"],
            "content": document["text"]
        }

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Document preview failed. Please try again."
        )


@app.delete("/documents/{filename}")
def remove_document(filename: str):
    file_path = get_uploaded_file(filename)

    delete_document(filename)
    file_path.unlink(missing_ok=True)

    return {
        "message": "Document deleted successfully.",
        "filename": filename
    }


# CHAT ENDPOINTS

@app.post("/chats")
def new_chat(request: ChatCreateRequest):
    filename = request.document_filename

    get_uploaded_file(filename)

    available_documents = {
        document["filename"]
        for document in list_stored_documents()
    }

    if filename not in available_documents:
        raise HTTPException(
            status_code=404,
            detail="Document has not been indexed."
        )

    chat = create_chat(document_filename=filename)

    return {
        "message": "Chat created successfully.",
        "chat": chat
    }


@app.get("/chats")
def get_chats():
    return {"chats": list_chats()}


@app.get("/chats/{chat_id}")
def open_chat(chat_id: str):
    chat = get_chat(chat_id)

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )

    return {
        "chat": chat,
        "messages": get_chat_messages(chat_id)
    }


@app.patch("/chats/{chat_id}")
def update_chat(chat_id: str, request: ChatRenameRequest):
    title = request.title.strip()

    if not title:
        raise HTTPException(
            status_code=400,
            detail="Chat title cannot be empty."
        )

    if len(title) > 100:
        raise HTTPException(
            status_code=400,
            detail="Chat title is too long."
        )

    if not get_chat(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )

    chat = rename_chat(chat_id, title)

    return {
        "message": "Chat renamed successfully.",
        "chat": chat
    }


@app.delete("/chats/{chat_id}")
def remove_chat(chat_id: str):
    if not get_chat(chat_id):
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )

    delete_chat(chat_id)

    return {
        "message": "Chat deleted successfully."
    }


@app.post("/chats/{chat_id}/messages")
def send_chat_message(chat_id: str, request: ChatMessageRequest):
    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    if not 1 <= request.top_k <= 20:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 20."
        )

    chat = get_chat(chat_id)

    if not chat:
        raise HTTPException(
            status_code=404,
            detail="Chat not found."
        )

    filename = chat["document_filename"]

    get_uploaded_file(filename)

    available_documents = {
        document["filename"]
        for document in list_stored_documents()
    }

    if filename not in available_documents:
        raise HTTPException(
            status_code=404,
            detail="The chat's document is no longer indexed."
        )

    save_message(
        chat_id=chat_id,
        role="user",
        content=question
    )

    try:
        result = run_rag_pipeline(
            question=question,
            top_k=request.top_k,
            filename=filename
        )

        save_message(
            chat_id=chat_id,
            role="assistant",
            content=result["answer"],
            sources=result["sources"]
        )

        return {
            "chat_id": chat_id,
            "document_filename": filename,
            **result
        }

    except Exception:
        import logging

        logging.exception(
            "Chat message processing failed for chat_id=%s",
            chat_id
        )

        raise HTTPException(
            status_code=500,
            detail="Question processing failed. Please try again."
        )
