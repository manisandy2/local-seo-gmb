# LocalSEO AI — Backend

FastAPI backend for the LocalSEO AI multi-tenant Local SEO SaaS platform.

## 1. Technology Stack

- Python 3.10+
- FastAPI
- Uvicorn
- Pydantic Settings
- SQLAlchemy 2
- PostgreSQL 16
- Alembic
- Redis
- Pytest
- HTTPX
- Ruff

## 2. Project Structure

```text
backend/
├── alembic/
│   ├── versions/
│   └── env.py
├── app/
│   ├── api/
│   │   └── v1/
│   │       └── endpoints/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── tests/
├── .env
├── .env.example
├── alembic.ini
├── compose.yaml
├── requirements.txt
└── README.md
```

## 3. Installation

Create and activate the virtual environment:

    python3 -m venv .venv
    source .venv/bin/activate

Install dependencies:

    pip install -r requirements.txt

Create `.env` using `.env.example` as a reference.
Never commit `.env` or expose database credentials.

## 4. Environment Variables

Required:
- POSTGRES_DB
- POSTGRES_USER
- POSTGRES_PASSWORD

Optional:
- LOCALSEO_APP_NAME
- LOCALSEO_ENVIRONMENT
- LOCALSEO_API_V1_PREFIX

Database defaults:
- Host: 127.0.0.1
- Port: 5432

## 5. PostgreSQL

Start PostgreSQL:

    docker compose up -d db

Check status:

    docker compose ps

Stop PostgreSQL without deleting its data:

    docker compose stop db

## 6. Database Migrations

Check the current migration:

    alembic current

Generate a migration after changing SQLAlchemy models:

    alembic revision --autogenerate -m "describe your change"

Apply migrations:

    alembic upgrade head

PostgreSQL must be running before executing migration commands.

## 7. Run FastAPI

Start the development server:

    uvicorn app.main:app --reload --port 8000

API URL: http://localhost:8000

Swagger documentation: http://localhost:8000/docs

## 8. Implemented API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API welcome response |
| GET | /api/v1/health | Health check |
| POST | /api/v1/organizations | Create organization |

### Organization creation example

    {
      "name": "DJ Solution",
      "slug": "dj-solution"
    }

Responses:
- 201: Organization created.
- 409: Organization slug already exists.
- 422: Request validation failed.

## 9. Automated Testing

Run tests:

    pytest -v

Run lint checks:

    ruff check app tests

## 10. Current Implementation

- FastAPI application foundation
- Versioned API router
- Environment-based configuration
- PostgreSQL connection
- SQLAlchemy declarative base and session
- Alembic migration setup
- Organization database model
- Organization creation endpoint
- Health check endpoint
- Automated API tests

## 11. Planned Features

- Authentication and authorization
- Multi-tenant access control
- Google Business Profile integration
- Business and location management
- Review management
- Google Business Profile posts
- AI content generation
- Local SEO auditing
- Rank tracking
- Competitor analysis
- Redis caching
- Background task processing
- Analytics and reporting

## 12. Security

- Keep credentials in environment variables.
- Never commit `.env`.
- Protect Google OAuth credentials.
- Encrypt stored OAuth refresh tokens.
- Enforce tenant-level authorization.
- Require authorization before publishing content or modifying business profiles.

## 13. Development Status

Phase 2 — FastAPI Backend Foundation is under development.

Authentication, tenant authorization, and Google Business Profile integration are not yet implemented.
