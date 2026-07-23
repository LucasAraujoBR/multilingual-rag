from __future__ import annotations

from ollama import AsyncClient

from rag_multilingual.domain.ports.embedding_provider import EmbeddingProvider


class OllamaEmbeddingProvider(EmbeddingProvider):
    """Embeds text using a local Ollama model (default: bge-m3, multilingual)."""

    def __init__(self, host: str, model: str, dimension: int) -> None:
        self._client = AsyncClient(host=host)
        self._model = model
        self._dimension = dimension

    async def embed(self, text: str) -> list[float]:
        response = await self._client.embed(model=self._model, input=text)
        return response["embeddings"][0]

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        response = await self._client.embed(model=self._model, input=texts)
        return response["embeddings"]

    @property
    def dimension(self) -> int:
        return self._dimension
