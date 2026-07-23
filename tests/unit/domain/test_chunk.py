from __future__ import annotations

from uuid import uuid4

from rag_multilingual.domain.entities.chunk import Chunk
from rag_multilingual.domain.value_objects.language import Language


def test_chunk_with_embedding_sets_vector() -> None:
    chunk = Chunk(document_id=uuid4(), content="hello", position=0)

    chunk.with_embedding([0.1, 0.2, 0.3])

    assert chunk.embedding == [0.1, 0.2, 0.3]


def test_language_from_code_falls_back_to_unknown() -> None:
    assert Language.from_code("pt") is Language.PORTUGUESE
    assert Language.from_code("xx") is Language.UNKNOWN
