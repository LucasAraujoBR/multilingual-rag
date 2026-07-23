from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from rag_multilingual.domain.entities.document import Document


class DocumentRepository(ABC):
    """Port for persisting Document metadata, separate from its chunks/vectors."""

    @abstractmethod
    async def save(self, document: Document) -> None:
        ...

    @abstractmethod
    async def get(self, document_id: UUID) -> Document | None:
        ...

    @abstractmethod
    async def delete(self, document_id: UUID) -> None:
        ...
