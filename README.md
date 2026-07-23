# RAG Multilingual

A multilingual Retrieval-Augmented Generation service, structured with clean
architecture so the RAG logic stays independent of any specific vector
store, embedding model, or LLM.

## Architecture

See [`docs/architecture.html`](docs/architecture.html) for a visual diagram of
the layers, the ports/adapters map, and the ingest/query request flows.

```
src/rag_multilingual/
├── domain/            # Entities, value objects, and ports (interfaces).
│                       # No dependency on anything outside this layer.
│   ├── entities/       # Document, Chunk, Answer
│   ├── value_objects/  # Language
│   └── ports/          # EmbeddingProvider, LLMProvider, VectorStore, DocumentRepository
│
├── application/        # Use cases that orchestrate ports. Depends only on domain.
│   ├── use_cases/       # IngestDocumentUseCase, QueryRAGUseCase
│   └── services/        # TextChunker
│
├── infrastructure/     # Concrete adapters implementing domain ports.
│   ├── persistence/postgres/  # SQLAlchemy models, pgvector-backed VectorStore,
│   │                            Postgres-backed DocumentRepository
│   ├── providers/              # Ollama-backed EmbeddingProvider and LLMProvider
│   └── config/                 # Settings (env-driven)
│
└── interfaces/          # Delivery mechanism: FastAPI app, routers, DI wiring.
    └── api/
```

Dependencies point inward: `interfaces` → `infrastructure` → `application` →
`domain`. The domain and application layers never import FastAPI, SQLAlchemy,
or Ollama directly — they depend on the abstract ports in `domain/ports`,
and `infrastructure` provides the concrete implementations. This means you
can swap Postgres/pgvector for another vector store, or Ollama for a hosted
provider, by adding a new adapter — no changes to `domain` or `application`.

## Stack

- **API**: FastAPI
- **Vector store**: Postgres + [pgvector](https://github.com/pgvector/pgvector)
- **Embeddings / LLM**: local models served via [Ollama](https://ollama.com)
  - `bge-m3` for embeddings (multilingual, 1024-dim)
  - `llama3.1` for generation
- **Migrations**: Alembic (async)

## Getting started

1. **Install dependencies** (editable install, plus dev extras):
   ```bash
   python -m venv .venv && source .venv/bin/activate
   pip install -e ".[dev]"
   ```

2. **Start Postgres (pgvector) and Ollama**:
   ```bash
   docker compose -f docker/docker-compose.yml up -d
   ```

3. **Pull the local models** (once Ollama is up):
   ```bash
   ollama pull bge-m3
   ollama pull llama3.1
   ```

4. **Configure environment**:
   ```bash
   cp .env.example .env
   ```

5. **Run migrations** (creates the `vector` extension, `documents`, and `chunks` tables):
   ```bash
   alembic upgrade head
   ```

6. **Run the API**:
   ```bash
   python -m rag_multilingual.main
   # or: uvicorn rag_multilingual.interfaces.api.app:app --reload
   ```
   Docs at `http://localhost:8000/docs`.

7. **Run tests** (domain/application layers run with no infra required):
   ```bash
   pytest
   ```

## API

- `POST /api/v1/documents` — ingest a document (chunks, embeds, stores it).
- `POST /api/v1/query` — ask a question; retrieves relevant chunks and
  generates an answer in the same language as the question.
- `GET /health` — liveness check.

## Notes on the multilingual design

- `bge-m3` produces a shared embedding space across ~100 languages, so a
  question in one language can retrieve chunks written in another.
- The RAG system prompt (`application/use_cases/query_rag.py`) explicitly
  instructs the model to answer in the question's language regardless of the
  language of the retrieved context.
- `Language` is a closed value object (`domain/value_objects/language.py`) —
  extend it as you add support for more languages; unrecognized codes fall
  back to `UNKNOWN` rather than propagating an arbitrary string.

## Next steps to extend this scaffold

- Add language detection on ingest (populate `Language` automatically).
- Add a re-ranking step in `QueryRAGUseCase` for higher retrieval precision.
- Add a `DELETE /documents/{id}` endpoint (the repository/store ports already
  support it).
- Add integration tests against a real Postgres (e.g. via `testcontainers`).
