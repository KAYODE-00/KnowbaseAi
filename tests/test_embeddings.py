import pytest

from backend.embeddings import (
    generate_embeddings,
    generate_query_embedding,
)


class FakeEmbeddingModel:
    def encode(self, texts, convert_to_numpy, normalize_embeddings):
        assert convert_to_numpy is True
        assert normalize_embeddings is True

        return FakeVectors([
            [0.1, 0.2, 0.3] for _ in texts
        ])


class FakeVectors(list):
    def tolist(self):
        return list(self)


@pytest.fixture
def mock_embedding_model(monkeypatch):
    import backend.embeddings as embeddings

    monkeypatch.setattr(
        embeddings,
        "get_embedding_model",
        lambda: FakeEmbeddingModel(),
    )


def test_empty_text_list_returns_empty_list():
    assert generate_embeddings([]) == []


def test_generate_embeddings_returns_vectors(mock_embedding_model):
    result = generate_embeddings(["Hello world", "KnowledgeBase AI"])

    assert len(result) == 2
    assert result[0] == [0.1, 0.2, 0.3]
    assert result[1] == [0.1, 0.2, 0.3]


def test_empty_string_raises_value_error():
    with pytest.raises(ValueError, match="All texts must be non-empty strings"):
        generate_embeddings([""])


def test_whitespace_text_raises_value_error():
    with pytest.raises(ValueError, match="All texts must be non-empty strings"):
        generate_embeddings(["   "])


def test_non_string_text_raises_value_error():
    with pytest.raises(ValueError, match="All texts must be non-empty strings"):
        generate_embeddings(["Hello", 123])


def test_query_embedding_returns_single_vector(mock_embedding_model):
    result = generate_query_embedding("What is KnowledgeBase AI?")

    assert result == [0.1, 0.2, 0.3]


def test_empty_query_raises_value_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generate_query_embedding("")


def test_whitespace_query_raises_value_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generate_query_embedding("   ")


def test_non_string_query_raises_value_error():
    with pytest.raises(ValueError, match="Query cannot be empty"):
        generate_query_embedding(123)
