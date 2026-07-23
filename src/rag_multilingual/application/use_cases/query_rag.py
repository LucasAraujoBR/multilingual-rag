from __future__ import annotations

from dataclasses import dataclass

from rag_multilingual.domain.entities.answer import Answer, RetrievedChunk
from rag_multilingual.domain.ports.embedding_provider import EmbeddingProvider
from rag_multilingual.domain.ports.llm_provider import LLMProvider
from rag_multilingual.domain.ports.vector_store import VectorStore

_SYSTEM_PROMPT = (
    "You are a helpful assistant answering questions using only the provided "
    "context. Always answer in the same language the question was asked in, "
    "regardless of the language of the context. If the context does not "
    "contain the answer, say so instead of guessing."
)


@dataclass(slots=True)
class QueryRAGRequest:
    question: str
    top_k: int = 5


class QueryRAGUseCase:
    """Embeds a question, retrieves relevant chunks, and generates an answer."""

    def __init__(
        self,
        vector_store: VectorStore,
        embedding_provider: EmbeddingProvider,
        llm_provider: LLMProvider,
    ) -> None:
        self._vector_store = vector_store
        self._embeddings = embedding_provider
        self._llm = llm_provider

    async def execute(self, request: QueryRAGRequest) -> Answer:
        query_embedding = await self._embeddings.embed(request.question)
        retrieved = await self._vector_store.similarity_search(
            query_embedding, top_k=request.top_k
        )

        prompt = self._build_prompt(request.question, retrieved)
        answer_text = await self._llm.generate(prompt, system=_SYSTEM_PROMPT)
        return Answer(text=answer_text, sources=retrieved)

    @staticmethod
    def _build_prompt(question: str, retrieved: list[RetrievedChunk]) -> str:
        context = "\n\n".join(
            f"[{i + 1}] {r.chunk.content}" for i, r in enumerate(retrieved)
        )
        return (
            f"Context:\n{context}\n\n"
            f"Question: {question}\n\n"
            "Answer based only on the context above, citing sources as [n] "
            "where relevant."
        )
