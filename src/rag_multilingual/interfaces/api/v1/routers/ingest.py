from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from rag_multilingual.application.use_cases.ingest_document import (
    IngestDocumentRequest,
    IngestDocumentUseCase,
)
from rag_multilingual.interfaces.api.dependencies import get_ingest_use_case
from rag_multilingual.interfaces.api.v1.schemas.document import (
    DocumentResponse,
    IngestDocumentBody,
)

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def ingest_document(
    body: IngestDocumentBody,
    use_case: Annotated[IngestDocumentUseCase, Depends(get_ingest_use_case)],
) -> DocumentResponse:
    document = await use_case.execute(
        IngestDocumentRequest(
            title=body.title,
            content=body.content,
            language=body.language,
            source=body.source,
        )
    )
    return DocumentResponse(
        id=document.id,
        title=document.title,
        language=document.language,
        source=document.source,
    )
