from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from rag_multilingual.application.use_cases.query_rag import QueryRAGRequest, QueryRAGUseCase
from rag_multilingual.interfaces.api.dependencies import get_query_use_case
from rag_multilingual.interfaces.api.v1.schemas.query import AnswerResponse, QueryBody, SourceResponse

router = APIRouter(prefix="/query", tags=["query"])


@router.post("", response_model=AnswerResponse)
async def query_rag(
    body: QueryBody,
    use_case: Annotated[QueryRAGUseCase, Depends(get_query_use_case)],
) -> AnswerResponse:
    answer = await use_case.execute(
        QueryRAGRequest(question=body.question, top_k=body.top_k)
    )
    return AnswerResponse(
        text=answer.text,
        sources=[
            SourceResponse(content=r.chunk.content, score=r.score) for r in answer.sources
        ],
    )
