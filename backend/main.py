
from pathlib import Path
from uuid import uuid4

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.config import settings
from backend.ingestion import ingest_document
from backend.rag_pipeline import run_rag_pipeline
from backend.vector_store import (
    list_stored_documents,
    delete_document
)

app = FastAPI(
    title="KnowledgeBase AI API",
    description="AI-powered document intelligence and semantic search.",
    version="1.0.0"
)

# Frontend communication.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"]
)

settings.UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


class QuestionRequest(BaseModel):
    question: str
    top_k: int = 5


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


@app.post("/documents/upload")
async def upload_document(file: UploadFile = File(...)):

    if not file.filename:
        raise HTTPException(
            status_code=400,
            detail="No filename provided."
        )

    original_name = Path(file.filename).name
    extension = Path(original_name).suffix.lower()

    allowed_extensions = {".pdf", ".docx", ".txt", ".md"}

    if extension not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail="Unsupported file format."
        )

    content = await file.read()

    if not content:
        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty."
        )

    max_size = 20 * 1024 * 1024

    if len(content) > max_size:
        raise HTTPException(
            status_code=413,
            detail="File exceeds the 20 MB upload limit."
        )

    # Generate a unique stored filename.
    stored_name = f"{uuid4().hex}_{original_name}"
    file_path = settings.UPLOAD_DIR / stored_name

    try:
        file_path.write_bytes(content)

        result = ingest_document(file_path)

        return {
            "message": "Document uploaded and processed successfully.",
            "original_filename": original_name,
            **result
        }

    except Exception as error:
        file_path.unlink(missing_ok=True)

        raise HTTPException(
            status_code=500,
            detail=f"Document processing failed: {str(error)}"
        )


@app.get("/documents")
def get_documents():
    return {
        "documents": list_stored_documents()
    }


@app.delete("/documents/{filename}")
def remove_document(filename: str):

    safe_filename = Path(filename).name

    if safe_filename != filename:
        raise HTTPException(
            status_code=400,
            detail="Invalid filename."
        )

    file_path = settings.UPLOAD_DIR / safe_filename

    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    delete_document(safe_filename)
    file_path.unlink()

    return {
        "message": "Document deleted successfully.",
        "filename": safe_filename
    }


@app.post("/ask")
def ask_question(request: QuestionRequest):

    if not request.question.strip():
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty."
        )

    if not 1 <= request.top_k <= 20:
        raise HTTPException(
            status_code=400,
            detail="top_k must be between 1 and 20."
        )

    try:
        result = run_rag_pipeline(
            question=request.question,
            top_k=request.top_k
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Question processing failed: {str(error)}"
        )
