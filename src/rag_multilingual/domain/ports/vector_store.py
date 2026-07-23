from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from rag_multilingual.domain.entities.answer import RetrievedChunk
from rag_multilingual.domain.entities.chunk import Chunk


class VectorStore(ABC):
    """Port for persisting and similarity-searching chunk embeddings."""

    @abstractmethod
    async def add_chunks(self, chunks: list[Chunk]) -> None:
        """Persist chunks (with their embeddings) to the store."""

    @abstractmethod
    async def similarity_search(
        self, embedding: list[float], *, top_k: int = 5
    ) -> list[RetrievedChunk]:
        """Return the top_k chunks closest to the given embedding."""

    @abstractmethod
    async def delete_by_document_id(self, document_id: UUID) -> None:
        """Remove all chunks belonging to a document (e.g. on re-ingest)."""
