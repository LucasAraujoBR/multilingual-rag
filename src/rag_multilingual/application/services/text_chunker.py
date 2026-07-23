from __future__ import annotations


class TextChunker:
    """Splits raw text into overlapping fixed-size chunks.

    Character-based (not token-based) so it stays dependency-free and
    language-agnostic, which matters for a multilingual corpus. Swap in a
    tokenizer-aware chunker later if a specific model's context budget
    requires it.
    """

    def __init__(self, chunk_size: int = 1000, chunk_overlap: int = 200) -> None:
        if chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be smaller than chunk_size")
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def split(self, text: str) -> list[str]:
        text = text.strip()
        if not text:
            return []

        step = self._chunk_size - self._chunk_overlap
        chunks = []
        for start in range(0, len(text), step):
            chunk = text[start : start + self._chunk_size].strip()
            if chunk:
                chunks.append(chunk)
            if start + self._chunk_size >= len(text):
                break
        return chunks
