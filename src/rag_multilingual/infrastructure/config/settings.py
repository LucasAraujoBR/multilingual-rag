from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_prefix="RAG_", extra="ignore")

    # Postgres / pgvector
    database_url: str = "postgresql+asyncpg://rag:rag@localhost:5432/rag_multilingual"

    # Ollama
    ollama_host: str = "http://localhost:11434"
    embedding_model: str = "bge-m3"  # multilingual embeddings
    embedding_dimension: int = 1024  # must match embedding_model's output size
    llm_model: str = "llama3.1"

    # Chunking
    chunk_size: int = 1000
    chunk_overlap: int = 200

    # Retrieval
    default_top_k: int = 5

    # API
    api_title: str = "Multilingual RAG API"
    api_version: str = "0.1.0"


@lru_cache
def get_settings() -> Settings:
    return Settings()
