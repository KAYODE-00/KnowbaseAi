
from backend.embeddings import generate_query_embedding
from backend.vector_store import search_similar_chunks


def retrieve_documents(
    query: str,
    top_k: int = 5,
    filename: str | None = None
) -> list[dict]:

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    query_embedding = generate_query_embedding(query)

    return search_similar_chunks(
        query_embedding=query_embedding,
        top_k=top_k,
        filename=filename
    )
