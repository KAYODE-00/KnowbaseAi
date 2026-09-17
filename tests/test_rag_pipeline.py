
import pytest

from backend import rag_pipeline


def test_run_rag_pipeline_returns_expected_result(monkeypatch):
    retrieved_chunks = [
        {"text": "First source"},
        {"text": "Second source"},
    ]

    def fake_retrieve_documents(query, top_k, filename):
        return retrieved_chunks

    def fake_generate_answer(query, retrieved_chunks):
        return {
            "answer": "KnowledgeBase AI uses RAG.",
            "sources": ["document.pdf"],
        }

    monkeypatch.setattr(
        rag_pipeline, "retrieve_documents", fake_retrieve_documents
    )
    monkeypatch.setattr(
        rag_pipeline, "generate_answer", fake_generate_answer
    )

    result = rag_pipeline.run_rag_pipeline("What is RAG?")

    assert result == {
        "question": "What is RAG?",
        "answer": "KnowledgeBase AI uses RAG.",
        "sources": ["document.pdf"],
        "retrieved_chunks": 2,
    }


def test_run_rag_pipeline_rejects_empty_question():
    with pytest.raises(ValueError, match="Question cannot be empty"):
        rag_pipeline.run_rag_pipeline("")


def test_run_rag_pipeline_rejects_whitespace_question():
    with pytest.raises(ValueError, match="Question cannot be empty"):
        rag_pipeline.run_rag_pipeline("   ")


def test_run_rag_pipeline_rejects_non_string_question():
    with pytest.raises(ValueError, match="Question cannot be empty"):
        rag_pipeline.run_rag_pipeline(None)


def test_run_rag_pipeline_passes_arguments_to_retriever(monkeypatch):
    captured = {}

    def fake_retrieve_documents(query, top_k, filename):
        captured["query"] = query
        captured["top_k"] = top_k
        captured["filename"] = filename
        return []

    def fake_generate_answer(query, retrieved_chunks):
        return {"answer": "No sources found.", "sources": []}

    monkeypatch.setattr(
        rag_pipeline, "retrieve_documents", fake_retrieve_documents
    )
    monkeypatch.setattr(
        rag_pipeline, "generate_answer", fake_generate_answer
    )

    rag_pipeline.run_rag_pipeline(
        question="Explain this document",
        top_k=3,
        filename="report.pdf",
    )

    assert captured == {
        "query": "Explain this document",
        "top_k": 3,
        "filename": "report.pdf",
    }


def test_run_rag_pipeline_handles_no_retrieved_chunks(monkeypatch):
    monkeypatch.setattr(
        rag_pipeline, "retrieve_documents", lambda **kwargs: []
    )
    monkeypatch.setattr(
        rag_pipeline,
        "generate_answer",
        lambda **kwargs: {
            "answer": "No relevant information found.",
            "sources": [],
        },
    )

    result = rag_pipeline.run_rag_pipeline("What is in this document?")

    assert result["retrieved_chunks"] == 0
    assert result["sources"] == []
