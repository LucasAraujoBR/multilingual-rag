from __future__ import annotations

import pytest

from rag_multilingual.application.services.text_chunker import TextChunker


def test_split_returns_empty_list_for_blank_text() -> None:
    assert TextChunker().split("   ") == []


def test_split_respects_chunk_size_and_overlap() -> None:
    chunker = TextChunker(chunk_size=10, chunk_overlap=2)
    text = "a" * 25

    chunks = chunker.split(text)

    assert all(len(c) <= 10 for c in chunks)
    assert len(chunks) > 1


def test_rejects_overlap_not_smaller_than_chunk_size() -> None:
    with pytest.raises(ValueError):
        TextChunker(chunk_size=10, chunk_overlap=10)
