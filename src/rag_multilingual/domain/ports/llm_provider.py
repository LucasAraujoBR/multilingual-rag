from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Port for generating a natural-language answer from a prompt."""

    @abstractmethod
    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        """Return a completion for the given prompt."""
