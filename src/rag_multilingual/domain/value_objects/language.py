from __future__ import annotations

from enum import Enum


class Language(str, Enum):
    """ISO 639-1 codes for languages the system explicitly supports.

    Kept as an explicit enum (rather than a free string) so unsupported
    languages fail fast at the boundary instead of silently propagating.
    """

    ENGLISH = "en"
    PORTUGUESE = "pt"
    SPANISH = "es"
    FRENCH = "fr"
    GERMAN = "de"
    UNKNOWN = "und"

    @classmethod
    def from_code(cls, code: str) -> "Language":
        try:
            return cls(code.lower())
        except ValueError:
            return cls.UNKNOWN
