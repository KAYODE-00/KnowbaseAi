
import chromadb

from backend.config import settings

client = chromadb.PersistentClient(
    path=str(settings.VECTOR_DB_DIR)
)

collection = client.get_or_create_collection(
    name="knowledgebase_documents",
    metadata={"hnsw:space": "cosine"}
)


def store_chunks(
    filename: str,
    chunks: list[str],
    embeddings: list[list[float]]
) -> int:

    if len(chunks) != len(embeddings):
        raise ValueError("Chunks and embeddings must have the same length.")

    if not filename.strip():
        raise ValueError("Filename cannot be empty.")

    if not chunks:
        return 0

    ids = [f"{filename}:{index}" for index in range(len(chunks))]

    metadatas = [
        {"filename": filename, "chunk_index": index}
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
    collection.delete(where={"filename": filename})


def get_collection_count() -> int:
    return collection.count()


def list_stored_documents() -> list[dict]:

    results = collection.get(include=["metadatas"])

    documents = {}

    for metadata in results["metadatas"] or []:
        filename = metadata["filename"]

        if filename not in documents:
            documents[filename] = {
                "filename": filename,
                "chunks": 0
            }

        documents[filename]["chunks"] += 1

    return list(documents.values())
