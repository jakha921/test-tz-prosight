# Prosight Locus API

FastAPI service for reading RNACentral locus data from the public PostgreSQL database.

## Stack

- FastAPI
- SQLAlchemy 2.0
- PostgreSQL via `psycopg`
- JWT bearer authentication
- `uv` for dependency management

## Setup

```bash
uv sync
cp .env.example .env
```

Set `DATABASE_URL` in `.env` using the public RNACentral connection details from the task:

```env
DATABASE_URL=postgresql+psycopg://reader:<password>@hh-pgsql-public.ebi.ac.uk:5432/pfmegrnargs
JWT_SECRET_KEY=<local-secret>
```

Run the app:

```bash
uv run uvicorn app.main:app --reload
```

Swagger UI is available at `http://127.0.0.1:8000/docs`.

## Demo users

| Username | Password | Role |
| --- | --- | --- |
| `admin` | `admin` | full access, sideload allowed |
| `normal` | `normal` | locus fields only, sideload denied |
| `limited` | `limited` | only allowed `regionId` values |

Get a token:

```bash
curl -X POST http://127.0.0.1:8000/auth/token \
  -H 'Content-Type: application/json' \
  -d '{"username":"admin","password":"admin"}'
```

Query locus data:

```bash
curl 'http://127.0.0.1:8000/locus?assemblyId=ASM465v1&limit=10&sortBy=id' \
  -H "Authorization: Bearer <token>"
```

Use sideloading:

```bash
curl 'http://127.0.0.1:8000/locus?sideload=locusMembers&limit=10' \
  -H "Authorization: Bearer <admin-token>"
```

## Query parameters

- `id`: repeatable integer filter, for example `?id=155095&id=155107`
- `assemblyId`: single assembly identifier
- `regionId`: repeatable member region filter
- `membershipStatus`: `member` or `highlighted`
- `sideload`: `locusMembers`
- `limit`: page size, default `1000`, max `1000`
- `offset`: page offset, default `0`
- `sortBy`: `id`, `assemblyId`, `locusStart`, `locusStop`, or `memberCount`
- `sortOrder`: `asc` or `desc`

## Checks

```bash
uv run pytest
uv run ruff check .
```
