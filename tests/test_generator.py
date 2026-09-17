
from types import SimpleNamespace

import pytest
from backend import generator


def fake_groq(monkeypatch, answer="Test answer."):
    captured = {}

    class FakeCompletions:
        def create(self, **kwargs):
            captured.update(kwargs)
            return SimpleNamespace(
                choices=[
                    SimpleNamespace(
                        message=SimpleNamespace(content=answer)
                    )
                ]
            )

    class FakeGroq:
        def __init__(self, api_key):
            captured["api_key"] = api_key
            self.chat = SimpleNamespace(
                completions=FakeCompletions()
            )

    monkeypatch.setattr(generator, "Groq", FakeGroq)
    monkeypatch.setattr(generator.settings, "GROQ_API_KEY", "test-key")

    return captured


def sample_chunks():
    return [
        {
            "text": "RAG retrieves relevant document chunks.",
            "metadata": {
                "filename": "guide.pdf",
                "chunk_index": 2
            }
        }
    ]


def test_generate_answer_returns_answer_and_sources(monkeypatch):
    fake_groq(monkeypatch, "RAG retrieves relevant document chunks.")

    result = generator.generate_answer(
        "What is RAG?", sample_chunks()
    )

    assert result["answer"] == "RAG retrieves relevant document chunks."
    assert result["sources"] == [
        {"filename": "guide.pdf", "chunk_index": 2}
    ]


def test_generate_answer_returns_no_context_message():
    result = generator.generate_answer("What is RAG?", [])

    assert result["sources"] == []
    assert "couldn't find relevant information" in result["answer"]


@pytest.mark.parametrize("query", ["", "   ", None])
def test_generate_answer_rejects_invalid_query(query):
    with pytest.raises(ValueError, match="Question cannot be empty."):
        generator.generate_answer(query, [])


def test_generate_answer_rejects_missing_api_key(monkeypatch):
    monkeypatch.setattr(generator.settings, "GROQ_API_KEY", "")

    with pytest.raises(ValueError, match="GROQ_API_KEY is missing"):
        generator.generate_answer("Question?", sample_chunks())


def test_generate_answer_sends_context_to_groq(monkeypatch):
    captured = fake_groq(monkeypatch)

    generator.generate_answer(
        "What is RAG?", sample_chunks()
    )

    messages = captured["messages"]

    assert "RAG retrieves relevant document chunks." in messages[1]["content"]
    assert "What is RAG?" in messages[1]["content"]
    assert captured["temperature"] == 0.2
    assert captured["api_key"] == "test-key"


def test_generate_answer_includes_multiple_sources(monkeypatch):
    fake_groq(monkeypatch)

    chunks = sample_chunks() + [
        {
            "text": "Second document content.",
            "metadata": {
                "filename": "second.pdf",
                "chunk_index": 4
            }
        }
    ]

    result = generator.generate_answer(
        "Summarize both documents.", chunks
    )

    assert len(result["sources"]) == 2
    assert result["sources"][0]["filename"] == "guide.pdf"
    assert result["sources"][1]["filename"] == "second.pdf"
