from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from rag_multilingual.domain.value_objects.language import Language


class IngestDocumentBody(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    content: str = Field(min_length=1)
    language: Language = Language.UNKNOWN
    source: str | None = None


class DocumentResponse(BaseModel):
    id: UUID
    title: str
    language: Language
    source: str | None
