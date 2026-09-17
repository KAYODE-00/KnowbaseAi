from backend import retriever


def test_retrieve_documents_returns_matching_chunks(monkeypatch):
    expected_chunks = [
        {
            "text": "KnowledgeBase AI uses RAG.",
            "metadata": {"filename": "sample.txt"},
            "distance": 0.2
        }
    ]

    def fake_embedding(query):
        return [0.1, 0.2, 0.3]

    def fake_search(query_embedding, top_k, filename):
        return expected_chunks

    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        fake_embedding
    )
    monkeypatch.setattr(
        retriever,
        "search_similar_chunks",
        fake_search
    )

    result = retriever.retrieve_documents("What is RAG?")

    assert result == expected_chunks


def test_retrieve_documents_passes_arguments(monkeypatch):
    captured = {}

    def fake_embedding(query):
        captured["query"] = query
        return [0.1, 0.2]

    def fake_search(query_embedding, top_k, filename):
        captured["embedding"] = query_embedding
        captured["top_k"] = top_k
        captured["filename"] = filename
        return []

    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        fake_embedding
    )
    monkeypatch.setattr(
        retriever,
        "search_similar_chunks",
        fake_search
    )

    retriever.retrieve_documents(
        query="Explain embeddings",
        top_k=3,
        filename="guide.pdf"
    )

    assert captured["query"] == "Explain embeddings"
    assert captured["embedding"] == [0.1, 0.2]
    assert captured["top_k"] == 3
    assert captured["filename"] == "guide.pdf"


def test_retrieve_documents_rejects_empty_query():
    try:
        retriever.retrieve_documents("")
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Search query cannot be empty."


def test_retrieve_documents_rejects_whitespace_query():
    try:
        retriever.retrieve_documents("   ")
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Search query cannot be empty."


def test_retrieve_documents_rejects_non_string_query():
    try:
        retriever.retrieve_documents(None)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Search query cannot be empty."


def test_retrieve_documents_rejects_zero_top_k():
    try:
        retriever.retrieve_documents("test", top_k=0)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "top_k must be greater than zero."


def test_retrieve_documents_rejects_negative_top_k():
    try:
        retriever.retrieve_documents("test", top_k=-1)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "top_k must be greater than zero."


def test_retrieve_documents_returns_empty_list(monkeypatch):
    monkeypatch.setattr(
        retriever,
        "generate_query_embedding",
        lambda query: [0.1, 0.2]
    )
    monkeypatch.setattr(
        retriever,
        "search_similar_chunks",
        lambda **kwargs: []
    )

    result = retriever.retrieve_documents("No matching document")

    assert result == []
