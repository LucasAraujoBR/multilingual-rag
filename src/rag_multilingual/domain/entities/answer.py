from __future__ import annotations

from dataclasses import dataclass

from rag_multilingual.domain.entities.chunk import Chunk


@dataclass(slots=True)
class RetrievedChunk:
    """A chunk returned by similarity search, with its relevance score."""

    chunk: Chunk
    score: float


@dataclass(slots=True)
class Answer:
    """The final response produced by the RAG pipeline for a query."""

    text: str
    sources: list[RetrievedChunk]
