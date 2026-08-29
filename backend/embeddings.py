
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from backend.config import settings


@lru_cache(maxsize=1)
def get_embedding_model():
    """Load the embedding model once and reuse it."""
    return SentenceTransformer(settings.EMBEDDING_MODEL)


def generate_embeddings(texts: list[str]) -> list[list[float]]:
    """Convert multiple text chunks into numerical vectors."""

    if not texts:
        return []

    if not all(isinstance(text, str) and text.strip() for text in texts):
        raise ValueError("All texts must be non-empty strings.")

    model = get_embedding_model()

    vectors = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return vectors.tolist()


def generate_query_embedding(text: str) -> list[float]:
    """Convert a user's question into a numerical vector."""

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Query cannot be empty.")

    return generate_embeddings([text])[0]
