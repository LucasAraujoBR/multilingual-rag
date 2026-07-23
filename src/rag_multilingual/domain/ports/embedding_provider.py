from __future__ import annotations

from abc import ABC, abstractmethod


class EmbeddingProvider(ABC):
    """Port for turning text into vector embeddings.

    Infrastructure adapters (Ollama, HuggingFace, OpenAI, ...) implement
    this so the application layer never depends on a specific provider.
    """

    @abstractmethod
    async def embed(self, text: str) -> list[float]:
        """Embed a single piece of text (e.g. a search query)."""

    @abstractmethod
    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts in one call (e.g. document chunks)."""

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Size of the vectors this provider produces."""
