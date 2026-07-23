from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import UUID, uuid4

from rag_multilingual.domain.value_objects.language import Language


@dataclass(slots=True)
class Document:
    """A source document before it is split into chunks and embedded."""

    title: str
    content: str
    language: Language = Language.UNKNOWN
    source: str | None = None
    metadata: dict[str, str] = field(default_factory=dict)
    id: UUID = field(default_factory=uuid4)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
