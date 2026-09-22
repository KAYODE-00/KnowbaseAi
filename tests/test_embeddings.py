
from types import SimpleNamespace

import pytest

import backend.embeddings as embeddings
from backend.embeddings import (
    generate_embeddings,
    generate_query_embedding,
)


class FakeGeminiClient:
    def __init__(self):
        self.calls = []

        self.models = SimpleNamespace(
            embed_content=self.embed_content
        )

    def embed_content(self, model, contents, config):
        self.calls.append({
            "model": model,
            "contents": contents,
            "task_type": config.task_type,
            "output_dimensionality": config.output_dimensionality,
        })

        return SimpleNamespace(
            embeddings=[
                SimpleNamespace(values=[0.1, 0.2, 0.3])
                for _ in contents
            ]
        )


@pytest.fixture
def mock_gemini_client(monkeypatch):
    client = FakeGeminiClient()

    monkeypatch.setattr(
        embeddings,
        "get_embedding_client",
        lambda: client,
    )

    monkeypatch.setattr(
        embeddings.settings,
        "EMBEDDING_DIMENSIONS",
        3,
    )

    return client


def test_empty_text_list_returns_empty_list():
    assert generate_embeddings([]) == []


def test_generate_embeddings_returns_vectors(mock_gemini_client):
    result = generate_embeddings(["Hello world", "KnowledgeBase AI"])

    assert len(result) == 2
    assert result[0] == [0.1, 0.2, 0.3]
    assert result[1] == [0.1, 0.2, 0.3]

    assert mock_gemini_client.calls[0]["task_type"] == "RETRIEVAL_DOCUMENT"


def test_document_embedding_uses_configured_dimensions(mock_gemini_client):
    generate_embeddings(["Hello world"])

    assert mock_gemini_client.calls[0]["output_dimensionality"] == 3


def test_query_embedding_returns_single_vector(mock_gemini_client):
    result = generate_query_embedding("What is KnowledgeBase AI?")

    assert result == [0.1, 0.2, 0.3]
    assert mock_gemini_client.calls[0]["task_type"] == "RETRIEVAL_QUERY"


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError, match="All texts must be non-empty strings"):
        generate_embeddings([""])


def test_whitespace_text_raises_value_error():
    with pytest.raises(ValueError, match="All texts must be non-empty strings"):
        generate_embeddings(["   "])


def test_non_string_text_raises_value_error():
    with pytest.raises(ValueError, match="All texts must be non-empty strings"):
        generate_embeddings(["Hello", 123])


def test_empty_query_raises_value_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generate_query_embedding("")


def test_whitespace_query_raises_value_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generate_query_embedding("   ")


def test_non_string_query_raises_value_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generate_query_embedding(123)


def test_empty_gemini_response_raises_error(monkeypatch):
    client = SimpleNamespace(
        models=SimpleNamespace(
            embed_content=lambda **kwargs: SimpleNamespace(embeddings=[])
        )
    )

    monkeypatch.setattr(
        embeddings,
        "get_embedding_client",
        lambda: client,
    )

    with pytest.raises(RuntimeError, match="Gemini returned no embeddings"):
        generate_embeddings(["Hello world"])


def test_gemini_response_count_mismatch_raises_error(monkeypatch):
    client = SimpleNamespace(
        models=SimpleNamespace(
            embed_content=lambda **kwargs: SimpleNamespace(
                embeddings=[SimpleNamespace(values=[0.1, 0.2, 0.3])]
            )
        )
    )

    monkeypatch.setattr(
        embeddings,
        "get_embedding_client",
        lambda: client,
    )

    with pytest.raises(RuntimeError, match="unexpected number"):
        generate_embeddings(["First text", "Second text"])
