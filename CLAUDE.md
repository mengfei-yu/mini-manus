# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Repository layout

This repo contains two unrelated things:

- **`api/`** — the real project: a FastAPI backend for a self-hostable general-purpose AI Agent ("通用智能体"). **Nearly all work happens here.** All commands below assume `cd api` first.
- **`learn/`** — standalone tutorial scripts (numbered `3_x_*.py`, `4_x_*.py`) exploring LLM APIs, ReAct agents, and FastAPI basics. Each file runs independently; not part of the backend.

The codebase, comments, and docstrings are written in Chinese — match that when editing.

## Commands (run inside `api/`)

The project uses **uv** (not pip/poetry) with Python **3.14**.

```bash
uv sync                          # install all deps incl. dev group
uv run pytest                    # run the test suite (config in pyproject.toml)
uv run pytest tests/test_env_config.py::TestEnvConfig::test_env_variable  # single test
uv run uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload           # dev server
uv run alembic revision --autogenerate -m "msg"   # create a migration
uv run alembic upgrade head                        # apply migrations
```

Note: `dev.sh`/`run.sh` invoke `uvicorn main:app`, but the ASGI app actually lives at **`app.main:app`** — prefer that module path.

## Architecture

DDD-style layered architecture under `api/app/`. Dependencies point inward (interfaces → application → domain ← infrastructure):

- **`interfaces/`** — HTTP edge. `endpoints/` holds routers; `routes.py` aggregates them via `create_api_routes()` and `main.py` mounts everything under the `/api` prefix. `errors/exception_handlers.py` converts exceptions into the unified response envelope. `schemas/base.py` defines that envelope: `Response[T]` with `code`/`msg`/`data` and `.success()`/`.fail()` helpers.
- **`application/`** — use cases / services. `errors/exceptions.py` defines the `AppException` hierarchy (`BadRequestError`, `NotFoundError`, `ValidateError`, etc.), each carrying an HTTP `code`/`status_code` + message that the exception handlers turn into JSON.
- **`domain/`** — pure abstractions. `domain/external/storage.py` is the `ObjectStorage` abstract port that all storage backends implement.
- **`infrastructure/`** — concrete adapters: `storage/` (postgres, redis, cos, rustfs), `models/` (SQLAlchemy ORM), `logging/`.

### Cross-cutting patterns

- **Singletons via `@lru_cache`**: `get_settings()`, `get_postgres()`, `get_redis()`, `get_storage()` each return a cached single instance. This is the project's DI mechanism — call these accessors rather than constructing instances.
- **Lifespan-managed resources**: `app/main.py`'s `lifespan()` calls `.init()` on redis, postgres, and storage at startup and `.shutdown()` at teardown. New external resources should follow the same `init()/shutdown()` contract and be wired into `lifespan`.
- **Pluggable object storage**: `infrastructure/storage/__init__.py` has a `_STORAGE_PROVIDERS` registry mapping the `STORAGE_PROVIDER` config value (`cos` | `rustfs`) to an implementation class. `get_storage()` picks one at runtime. Add a new S3-compatible backend by implementing `ObjectStorage` and registering it here.
- **Async DB sessions**: the app uses `postgresql+asyncpg`. `get_db_session()` in `storage/postgres.py` is the FastAPI dependency yielding an `AsyncSession` with rollback-on-error. Postgres `init()` also installs the `uuid-ossp` extension.

### Configuration

`core/config.py` defines `Settings` (pydantic-settings) loaded from `api/.env` or environment variables. The `.env` file holds secrets (API keys, DB/redis/storage creds) and is gitignored. Key knobs: `SQLALCHEMY_DATABASE_URI`, `STORAGE_PROVIDER`, and the `COS_*` / `RUSTFS_*` blocks.

### Migrations (Alembic gotcha)

Alembic config (`alembic.ini` + `alembic/env.py`) is **separate from the app's runtime DB config**: `alembic.ini` hardcodes its own `sqlalchemy.url` using the **synchronous `psycopg2`** driver (not asyncpg), while the running app reads `SQLALCHEMY_DATABASE_URI` from `.env` using asyncpg. Keep both pointing at the same database. `env.py` autogenerates against `app.infrastructure.models.Base.metadata`, so any new ORM model must be imported in `infrastructure/models/__init__.py` to be picked up.
