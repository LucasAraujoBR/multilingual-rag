from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete
from sqlalchemy.ext.asyncio import AsyncSession

from rag_multilingual.domain.entities.document import Document
from rag_multilingual.domain.ports.document_repository import DocumentRepository
from rag_multilingual.domain.value_objects.language import Language
from rag_multilingual.infrastructure.persistence.postgres.models import DocumentModel


class PostgresDocumentRepository(DocumentRepository):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def save(self, document: Document) -> None:
        model = DocumentModel(
            id=document.id,
            title=document.title,
            content=document.content,
            language=document.language.value,
            source=document.source,
            doc_metadata=document.metadata,
            created_at=document.created_at,
        )
        self._session.add(model)
        await self._session.commit()

    async def get(self, document_id: UUID) -> Document | None:
        model = await self._session.get(DocumentModel, document_id)
        if model is None:
            return None
        return Document(
            id=model.id,
            title=model.title,
            content=model.content,
            language=Language.from_code(model.language),
            source=model.source,
            metadata=model.doc_metadata,
            created_at=model.created_at,
        )

    async def delete(self, document_id: UUID) -> None:
        await self._session.execute(
            delete(DocumentModel).where(DocumentModel.id == document_id)
        )
        await self._session.commit()
