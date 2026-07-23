from __future__ import annotations

from functools import lru_cache
from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from rag_multilingual.application.services.text_chunker import TextChunker
from rag_multilingual.application.use_cases.ingest_document import IngestDocumentUseCase
from rag_multilingual.application.use_cases.query_rag import QueryRAGUseCase
from rag_multilingual.domain.ports.embedding_provider import EmbeddingProvider
from rag_multilingual.domain.ports.llm_provider import LLMProvider
from rag_multilingual.infrastructure.config.settings import Settings, get_settings
from rag_multilingual.infrastructure.persistence.postgres.database import get_session
from rag_multilingual.infrastructure.persistence.postgres.document_repository import (
    PostgresDocumentRepository,
)
from rag_multilingual.infrastructure.persistence.postgres.pgvector_store import PgVectorStore
from rag_multilingual.infrastructure.providers.ollama_embedding_provider import (
    OllamaEmbeddingProvider,
)
from rag_multilingual.infrastructure.providers.ollama_llm_provider import OllamaLLMProvider

SettingsDep = Annotated[Settings, Depends(get_settings)]
SessionDep = Annotated[AsyncSession, Depends(get_session)]


@lru_cache
def get_embedding_provider() -> EmbeddingProvider:
    settings = get_settings()
    return OllamaEmbeddingProvider(
        host=settings.ollama_host,
        model=settings.embedding_model,
        dimension=settings.embedding_dimension,
    )


@lru_cache
def get_llm_provider() -> LLMProvider:
    settings = get_settings()
    return OllamaLLMProvider(host=settings.ollama_host, model=settings.llm_model)


def get_text_chunker(settings: SettingsDep) -> TextChunker:
    return TextChunker(chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap)


def get_ingest_use_case(
    session: SessionDep,
    settings: SettingsDep,
    chunker: Annotated[TextChunker, Depends(get_text_chunker)],
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
) -> IngestDocumentUseCase:
    return IngestDocumentUseCase(
        document_repository=PostgresDocumentRepository(session),
        vector_store=PgVectorStore(session),
        embedding_provider=embeddings,
        chunker=chunker,
    )


def get_query_use_case(
    session: SessionDep,
    embeddings: Annotated[EmbeddingProvider, Depends(get_embedding_provider)],
    llm: Annotated[LLMProvider, Depends(get_llm_provider)],
) -> QueryRAGUseCase:
    return QueryRAGUseCase(
        vector_store=PgVectorStore(session),
        embedding_provider=embeddings,
        llm_provider=llm,
    )
