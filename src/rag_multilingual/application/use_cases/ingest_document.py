from __future__ import annotations

from dataclasses import dataclass

from rag_multilingual.application.services.text_chunker import TextChunker
from rag_multilingual.domain.entities.chunk import Chunk
from rag_multilingual.domain.entities.document import Document
from rag_multilingual.domain.ports.document_repository import DocumentRepository
from rag_multilingual.domain.ports.embedding_provider import EmbeddingProvider
from rag_multilingual.domain.ports.vector_store import VectorStore
from rag_multilingual.domain.value_objects.language import Language


@dataclass(slots=True)
class IngestDocumentRequest:
    title: str
    content: str
    language: Language = Language.UNKNOWN
    source: str | None = None


class IngestDocumentUseCase:
    """Splits a document into chunks, embeds them, and persists both."""

    def __init__(
        self,
        document_repository: DocumentRepository,
        vector_store: VectorStore,
        embedding_provider: EmbeddingProvider,
        chunker: TextChunker,
    ) -> None:
        self._documents = document_repository
        self._vector_store = vector_store
        self._embeddings = embedding_provider
        self._chunker = chunker

    async def execute(self, request: IngestDocumentRequest) -> Document:
        document = Document(
            title=request.title,
            content=request.content,
            language=request.language,
            source=request.source,
        )
        await self._documents.save(document)

        raw_chunks = self._chunker.split(document.content)
        if not raw_chunks:
            return document

        vectors = await self._embeddings.embed_batch(raw_chunks)
        chunks = [
            Chunk(
                document_id=document.id,
                content=text,
                position=position,
                language=document.language,
                embedding=vector,
            )
            for position, (text, vector) in enumerate(zip(raw_chunks, vectors))
        ]
        await self._vector_store.add_chunks(chunks)
        return document
