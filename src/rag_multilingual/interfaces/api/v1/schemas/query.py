from __future__ import annotations

from pydantic import BaseModel, Field


class QueryBody(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)


class SourceResponse(BaseModel):
    content: str
    score: float


class AnswerResponse(BaseModel):
    text: str
    sources: list[SourceResponse]
