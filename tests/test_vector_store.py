import pytest

import backend.vector_store as vector_store


class FakeCollection:
    def __init__(self):
        self.upsert_data = None
        self.query_data = None
        self.deleted_data = None

    def upsert(self, **kwargs):
        self.upsert_data = kwargs

    def query(self, **kwargs):
        self.query_data = kwargs

        return {
            "documents": [["First chunk", "Second chunk"]],
            "metadatas": [
                [
                    {"filename": "policy.pdf", "chunk_index": 0},
                    {"filename": "policy.pdf", "chunk_index": 1},
                ]
            ],
            "distances": [[0.1, 0.2]],
        }

    def delete(self, **kwargs):
        self.deleted_data = kwargs

    def count(self):
        return 5

    def get(self, **kwargs):
        return {
            "metadatas": [
                {"filename": "policy.pdf", "chunk_index": 0},
                {"filename": "policy.pdf", "chunk_index": 1},
                {"filename": "resume.pdf", "chunk_index": 0},
            ]
        }


@pytest.fixture
def fake_collection(monkeypatch):
    collection = FakeCollection()

    monkeypatch.setattr(
        vector_store,
        "collection",
        collection,
    )

    return collection


def test_store_chunks_successfully(fake_collection):
    result = vector_store.store_chunks(
        "policy.pdf",
        ["First chunk", "Second chunk"],
        [[0.1, 0.2], [0.3, 0.4]],
    )

    assert result == 2
    assert fake_collection.upsert_data["ids"] == [
        "policy.pdf:0",
        "policy.pdf:1",
    ]


def test_store_chunks_rejects_different_lengths():
    with pytest.raises(ValueError, match="same length"):
        vector_store.store_chunks(
            "policy.pdf",
            ["First chunk"],
            [],
        )


def test_store_chunks_rejects_empty_filename():
    with pytest.raises(ValueError, match="Filename cannot be empty"):
        vector_store.store_chunks(
            " ",
            ["First chunk"],
            [[0.1, 0.2]],
        )


def test_store_chunks_returns_zero_for_empty_chunks():
    result = vector_store.store_chunks("policy.pdf", [], [])

    assert result == 0


def test_search_similar_chunks_returns_matches(fake_collection):
    result = vector_store.search_similar_chunks(
        [0.1, 0.2],
        top_k=2,
    )

    assert len(result) == 2
    assert result[0]["text"] == "First chunk"
    assert result[0]["distance"] == 0.1


def test_search_can_filter_by_filename(fake_collection):
    vector_store.search_similar_chunks(
        [0.1, 0.2],
        filename="policy.pdf",
    )

    assert fake_collection.query_data["where"] == {
        "filename": "policy.pdf"
    }


def test_search_rejects_empty_query_embedding():
    with pytest.raises(ValueError, match="Query embedding cannot be empty"):
        vector_store.search_similar_chunks([])


def test_search_rejects_invalid_top_k():
    with pytest.raises(ValueError, match="top_k must be greater than zero"):
        vector_store.search_similar_chunks([0.1, 0.2], top_k=0)


def test_delete_document(fake_collection):
    vector_store.delete_document("policy.pdf")

    assert fake_collection.deleted_data == {
        "where": {"filename": "policy.pdf"}
    }


def test_get_collection_count(fake_collection):
    assert vector_store.get_collection_count() == 5


def test_list_stored_documents(fake_collection):
    result = vector_store.list_stored_documents()

    assert result == [
        {"filename": "policy.pdf", "chunks": 2},
        {"filename": "resume.pdf", "chunks": 1},
    ]
