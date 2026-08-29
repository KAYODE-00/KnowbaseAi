
import chromadb

from backend.config import settings


# Create a persistent ChromaDB client.
# Data remains saved on disk when the application stops.
client = chromadb.PersistentClient(
    path=str(settings.VECTOR_DB_DIR)
)


# Create or connect to our document collection.
collection = client.get_or_create_collection(
    name="knowledgebase_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(
    filename: str,
    chunks: list[str],
    embeddings: list[list[float]]
) -> int:
    """Store document chunks, embeddings and metadata."""

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings must have equal lengths.")

    if not filename.strip():
        raise ValueError("Filename cannot be empty.")

    if not chunks:
        return 0

    ids = [
        f"{filename}:{index}"
        for index in range(len(chunks))
    ]

    metadatas = [
        {
            "filename": filename,
            "chunk_index": index
        }
        for index in range(len(chunks))
    ]

    collection.upsert(
        ids=ids,
        documents=chunks,
        embeddings=embeddings,
        metadatas=metadatas
    )

    return len(chunks)


def search_similar_chunks(
    query_embedding: list[float],
    top_k: int = 5
) -> list[dict]:
    """Find document chunks most similar to a query."""

    if not query_embedding:
        raise ValueError("Query embedding cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    matches = []

    for index, document in enumerate(results["documents"][0]):
        matches.append({
            "text": document,
            "metadata": results["metadatas"][0][index],
            "distance": results["distances"][0][index]
        })

    return matches


def delete_document(filename: str) -> None:
    """Delete all stored chunks belonging to a document."""

    collection.delete(
        where={"filename": filename}
    )


def get_collection_count() -> int:
    """Return the total number of stored chunks."""

    return collection.count()
