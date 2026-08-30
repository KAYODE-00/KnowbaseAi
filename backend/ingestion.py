
from pathlib import Path

from backend.loader import load_document
from backend.chunker import chunk_text
from backend.embeddings import generate_embeddings
from backend.vector_store import store_chunks


def ingest_document(file_path: str | Path) -> dict:
    """
    Extract a document, split it into chunks,
    generate embeddings and store everything.
    """

    # Step 1: Extract document text.
    document = load_document(file_path)

    filename = document["filename"]
    text = document["text"]

    # Step 2: Divide the extracted text.
    chunks = chunk_text(text)

    if not chunks:
        raise ValueError("Document produced no text chunks.")

    # Step 3: Generate numerical embeddings.
    embeddings = generate_embeddings(chunks)

    # Step 4: Store chunks and embeddings.
    stored_count = store_chunks(
        filename=filename,
        chunks=chunks,
        embeddings=embeddings
    )

    return {
        "filename": filename,
        "file_type": document["file_type"],
        "character_count": document["character_count"],
        "chunk_count": len(chunks),
        "stored_count": stored_count,
        "status": "success"
    }
