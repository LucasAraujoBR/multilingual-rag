from __future__ import annotations

from ollama import AsyncClient

from rag_multilingual.domain.ports.llm_provider import LLMProvider


class OllamaLLMProvider(LLMProvider):
    """Generates answers using a local Ollama chat model."""

    def __init__(self, host: str, model: str) -> None:
        self._client = AsyncClient(host=host)
        self._model = model

    async def generate(self, prompt: str, *, system: str | None = None) -> str:
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = await self._client.chat(model=self._model, messages=messages)
        return response["message"]["content"]
