# RAG Multilingual

A multilingual Retrieval-Augmented Generation service, structured with clean
architecture so the RAG logic stays independent of any specific vector
store, embedding model, or LLM.

## Architecture

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/architecture-diagram-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="docs/architecture-diagram-light.svg">
  <img alt="Layer diagram: Interfaces depends on Application and Infrastructure, both of which depend on the Domain core. Infrastructure implements Domain's ports." src="docs/architecture-diagram-light.svg">
</picture>

Code is organized into four layers under `src/rag_multilingual/`. **Domain**
sits at the center and depends on nothing. **Application** and
**Infrastructure** both depend on domain — application orchestrates the
ports, infrastructure implements them. **Interfaces** is the composition
root: it wires a concrete infrastructure adapter into an application use
case through FastAPI's dependency injection, at request time.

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

### Ports & adapters

| Port (domain)        | Adapter (infrastructure)                                    | Backs onto                                  |
|-----------------------|--------------------------------------------------------------|----------------------------------------------|
| `EmbeddingProvider`   | `OllamaEmbeddingProvider` — `embed()` / `embed_batch()`       | Ollama · `bge-m3` (1024-dim, multilingual)    |
| `LLMProvider`         | `OllamaLLMProvider` — `generate()`                            | Ollama · `llama3.1`                           |
| `VectorStore`         | `PgVectorStore` — `add_chunks()` / `similarity_search()` / `delete_by_document_id()` | PostgreSQL + pgvector, HNSW cosine index |
| `DocumentRepository`  | `PostgresDocumentRepository` — `save()` / `get()` / `delete()` | PostgreSQL, `documents` table                 |

### Request flows

**Ingesting a document**
`POST /documents` → `IngestDocumentUseCase` → `TextChunker.split()` → `EmbeddingProvider` (bge-m3, batched) → `VectorStore` + `DocumentRepository` (pgvector · Postgres) → `201 Created`

**Answering a question**
`POST /query` → `QueryRAGUseCase` → `EmbeddingProvider.embed()` (question → vector) → `VectorStore.similarity_search()` (cosine, top_k) → `LLMProvider.generate()` (llama3.1, context prompt) → `Answer` (text + cited sources)

For the full interactive version of all of the above — with legend, hover
states, and theming — open [`docs/architecture.html`](docs/architecture.html)
in a browser.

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
