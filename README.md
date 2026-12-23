# RAG Engineering Lab

Phase 00 establishes the shared foundation for twelve independent RAG architectures: one Next.js dashboard, one FastAPI modular monolith, and PostgreSQL 16. Future AI/vector integrations are intentionally deferred.

## Stack

Next.js App Router, TypeScript, Tailwind CSS, FastAPI, Python 3.11+, synchronous SQLAlchemy 2, Alembic, Psycopg 3, PostgreSQL 16, Docker Compose, Pytest, HTTPX, and ESLint.

## Setup (Windows PowerShell)

```powershell
Copy-Item .env.example .env
Copy-Item backend/.env.example backend/.env
Copy-Item frontend/.env.example frontend/.env.local
docker compose up -d postgres
py -3.11 -m venv backend/.venv
backend/.venv/Scripts/Activate.ps1
python -m pip install -r backend/requirements.txt
cd backend
alembic upgrade head
python -m uvicorn app.main:app --reload
```

In another PowerShell window:

```powershell
cd frontend
npm install
npm run dev
```

If port 5432 is occupied, set `POSTGRES_PORT` in the root `.env` and update `DATABASE_URL` in `backend/.env` to the same host port. The frontend defaults to `http://localhost:8000`; override it with `NEXT_PUBLIC_API_BASE_URL`.

## URLs

Frontend: http://localhost:3000 · API: http://localhost:8000 · Swagger: http://localhost:8000/docs · pgAdmin: http://localhost:5050 · PostgreSQL: localhost:5432

## Commands

```powershell
# backend tests
cd backend; pytest
# migrations
alembic revision --autogenerate -m "description"
alembic upgrade head
# frontend checks
cd ..\frontend; npm run lint; npm run build
# stop database; named volume persists data
cd ..; docker compose down
```

## Architecture

The backend owns application data and exposes versioned APIs under `/api/v1`. Global integrations are separate from module-specific code. The module registry is intentionally in code and no application tables are created in Phase 00. Qdrant, pgvector, authentication, Redis/Celery, paid services, and AI dependencies are out of scope.

## Troubleshooting

Use `docker compose ps` and `docker compose logs postgres` to inspect PostgreSQL. A red dashboard status means the API or database health check is unavailable. Confirm the two `.env` files and that the backend CORS origin matches `http://localhost:3000`. Stop processes holding ports with `Get-NetTCPConnection -LocalPort 5432` and adjust `POSTGRES_PORT` if needed.

## Next session

Start PostgreSQL, activate `backend/.venv`, run the API, then run the frontend. Verify `/api/v1/health`, `/api/v1/modules`, tests, lint, and build before beginning the next phase.

