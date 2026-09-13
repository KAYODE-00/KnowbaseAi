import pytest

from backend.chunker import chunk_text


def test_empty_text_returns_empty_list():
    assert chunk_text("   ") == []


def test_short_text_returns_one_chunk():
    assert chunk_text("Hello world", chunk_size=100, chunk_overlap=10) == [
        "Hello world"
    ]


def test_text_is_stripped_before_chunking():
    assert chunk_text("  Hello world  ", chunk_size=100, chunk_overlap=10) == [
        "Hello world"
    ]


def test_chunks_do_not_exceed_chunk_size():
    text = "one two three four five six seven eight nine ten"
    chunks = chunk_text(text, chunk_size=15, chunk_overlap=3)

    assert len(chunks) > 1
    assert all(len(chunk) <= 15 for chunk in chunks)


def test_invalid_text_type_raises_type_error():
    with pytest.raises(TypeError, match="Text must be a string"):
        chunk_text(123)


def test_zero_chunk_size_raises_value_error():
    with pytest.raises(ValueError, match="Chunk size must be greater than zero"):
        chunk_text("Hello world", chunk_size=0, chunk_overlap=0)


def test_negative_overlap_raises_value_error():
    with pytest.raises(ValueError, match="Chunk overlap must be non-negative"):
        chunk_text("Hello world", chunk_size=10, chunk_overlap=-1)


def test_overlap_equal_to_chunk_size_raises_value_error():
    with pytest.raises(ValueError, match="Chunk overlap must be non-negative"):
        chunk_text("Hello world", chunk_size=10, chunk_overlap=10)


def test_zero_overlap_is_allowed():
    text = "one two three four five six"
    chunks = chunk_text(text, chunk_size=10, chunk_overlap=0)

    assert len(chunks) > 1
    assert all(chunk for chunk in chunks)


def test_chunks_are_not_empty():
    chunks = chunk_text(
        "one two three four five six seven eight",
        chunk_size=12,
        chunk_overlap=3,
    )

    assert all(chunk.strip() for chunk in chunks)
