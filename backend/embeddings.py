
from functools import lru_cache

from google import genai
from google.genai import types

from backend.config import settings


@lru_cache(maxsize=1)
def get_embedding_client():
    """Create and reuse the Gemini API client."""

    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    return genai.Client(api_key=settings.GEMINI_API_KEY)


def _generate_embeddings(
    texts: list[str],
    task_type: str,
) -> list[list[float]]:
    """Generate embeddings using Gemini."""

    if not texts:
        return []

    if not all(isinstance(text, str) and text.strip() for text in texts):
        raise ValueError("All texts must be non-empty strings.")

    client = get_embedding_client()
    vectors = []

    # Process batches to avoid sending too many texts in one request.
    batch_size = 100

    for start in range(0, len(texts), batch_size):
        batch = texts[start:start + batch_size]

        response = client.models.embed_content(
            model=settings.EMBEDDING_MODEL,
            contents=batch,
            config=types.EmbedContentConfig(
                task_type=task_type,
                output_dimensionality=settings.EMBEDDING_DIMENSIONS,
            ),
        )

        if not response.embeddings:
            raise RuntimeError("Gemini returned no embeddings.")

        if len(response.embeddings) != len(batch):
            raise RuntimeError("Gemini returned an unexpected number of embeddings.")

        vectors.extend(
            embedding.values
            for embedding in response.embeddings
        )

    return vectors


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Generate embeddings for document chunks."""

    return _generate_embeddings(
        texts,
        task_type="RETRIEVAL_DOCUMENT",
    )


def generate_query_embedding(text: str) -> list[float]:
    """Generate an embedding for a user's question."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Query cannot be empty.")

    return _generate_embeddings(
        [text],
        task_type="RETRIEVAL_QUERY",
    )[0]
