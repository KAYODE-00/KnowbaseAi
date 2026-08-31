
from backend.embeddings import generate_query_embedding
from backend.vector_store import search_similar_chunks


def retrieve_documents(
    query: str,
    top_k: int = 5
) -> list[dict]:
    """
    Retrieve the most relevant document chunks
    for a user's question.
    """

    if not isinstance(query, str) or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if top_k <= 0:
        raise ValueError("top_k must be greater than zero.")

    query_embedding = generate_query_embedding(query)

    results = search_similar_chunks(
        query_embedding=query_embedding,
        top_k=top_k
    )

    return results
