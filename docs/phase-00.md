# Phase 00 — Global Project Foundation

## Objective

Create the runnable shared foundation for the RAG Engineering Lab without implementing blog management, AI integrations, or future RAG features.

## Decisions

- Modular monolith with one Next.js frontend and one FastAPI backend.
- Synchronous SQLAlchemy and Psycopg 3 for the initial database layer.
- PostgreSQL 16 runs in Docker Compose with a named persistent volume and health check.
- Module registry remains in code; no application database tables are created yet.
- CORS allows only the configured local frontend origin.
- Deferred: Groq, LangChain, LangGraph, Sentence Transformers, PyTorch, Qdrant, RAGAS, React Flow, Recharts, Zustand, TanStack Query, auth, Redis, and Celery.

## Implemented

FastAPI root, health, and module endpoints; environment settings; database session dependency; Alembic configuration; CORS and logging; Docker PostgreSQL; backend tests with dependency overrides; responsive dashboard; live health/module fetching; Naive RAG route; documentation and environment examples.

## API

- `GET /` — application name, version, and running status.
- `GET /api/v1/health` — application and PostgreSQL status; returns 503 when the database query fails.
- `GET /api/v1/modules` — 12 planned modules and the registered Naive RAG module.

## Verification

Run `docker compose up -d postgres`, `alembic upgrade head`, `pytest`, `npm run lint`, and `npm run build`. Manual integration verification: open Swagger, call the health endpoint against the container, stop PostgreSQL and confirm HTTP 503/dashboard unavailable state, then restart it and confirm recovery. Confirm persistence by restarting the container and checking its health/data volume.

## Acceptance criteria

The scaffold, Compose service, API, Alembic setup, frontend routes, live connectivity states, tests, and docs are implemented. Full runtime acceptance requires executing the commands above in an environment with Docker and npm dependencies available.

## Known limitations

There are no application tables or migrations yet, and the future RAG module features are placeholders by design. Frontend API calls require the backend to be running and currently use a simple fetch client without a data-fetching library.

