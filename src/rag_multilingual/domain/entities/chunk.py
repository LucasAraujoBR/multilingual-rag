from __future__ import annotations

from dataclasses import dataclass, field
from uuid import UUID, uuid4

from rag_multilingual.domain.value_objects.language import Language


@dataclass(slots=True)
class Chunk:
    """A retrievable unit of text produced by splitting a Document."""

    document_id: UUID
    content: str
    position: int
    language: Language = Language.UNKNOWN
    embedding: list[float] | None = None
    id: UUID = field(default_factory=uuid4)

    def with_embedding(self, embedding: list[float]) -> "Chunk":
        self.embedding = embedding
        return self
