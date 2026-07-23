from __future__ import annotations

from fastapi import FastAPI

from rag_multilingual.infrastructure.config.settings import get_settings
from rag_multilingual.interfaces.api.v1.routers import ingest, query


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.api_title, version=settings.api_version)

    app.include_router(ingest.router, prefix="/api/v1")
    app.include_router(query.router, prefix="/api/v1")

    @app.get("/health", tags=["health"])
    async def health() -> dict[str, str]:
        return {"status": "ok"}

    return app


app = create_app()
