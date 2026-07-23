from __future__ import annotations

from uuid import UUID

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from rag_multilingual.domain.entities.answer import RetrievedChunk
from rag_multilingual.domain.entities.chunk import Chunk
from rag_multilingual.domain.ports.vector_store import VectorStore
from rag_multilingual.domain.value_objects.language import Language
from rag_multilingual.infrastructure.persistence.postgres.models import ChunkModel


class PgVectorStore(VectorStore):
    """VectorStore adapter backed by Postgres + the pgvector extension."""

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_chunks(self, chunks: list[Chunk]) -> None:
        for chunk in chunks:
            self._session.add(
                ChunkModel(
                    id=chunk.id,
                    document_id=chunk.document_id,
                    content=chunk.content,
                    position=chunk.position,
                    language=chunk.language.value,
                    embedding=chunk.embedding,
                )
            )
        await self._session.commit()

    async def similarity_search(
        self, embedding: list[float], *, top_k: int = 5
    ) -> list[RetrievedChunk]:
        distance = ChunkModel.embedding.cosine_distance(embedding)
        stmt = select(ChunkModel, distance.label("distance")).order_by(distance).limit(top_k)
        result = await self._session.execute(stmt)

        retrieved = []
        for model, dist in result.all():
            chunk = Chunk(
                id=model.id,
                document_id=model.document_id,
                content=model.content,
                position=model.position,
                language=Language.from_code(model.language),
                embedding=model.embedding,
            )
            # cosine_distance is 0 (identical) .. 2 (opposite); convert to a
            # 0..1 similarity score that's more intuitive to consumers.
            retrieved.append(RetrievedChunk(chunk=chunk, score=1 - dist / 2))
        return retrieved

    async def delete_by_document_id(self, document_id: UUID) -> None:
        await self._session.execute(
            delete(ChunkModel).where(ChunkModel.document_id == document_id)
        )
        await self._session.commit()
