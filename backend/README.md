# LocalSEO AI — Backend

FastAPI backend for the LocalSEO AI multi-tenant Local SEO SaaS platform.

The backend provides authentication, organization management, role-based access control, tenant isolation, database management, background task infrastructure, and API services.

## 1. Technology Stack

- Python 3.10+
- FastAPI
- Uvicorn
- Pydantic Settings
- SQLAlchemy 2
- PostgreSQL 16
- Alembic
- Redis
- Celery
- Pytest
- HTTPX
- Ruff
- Argon2 password hashing
- JWT authentication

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

Navigate to the backend directory:

```bash
cd ~/localseo-ai/backend
```

Create and activate the virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create `.env` using `.env.example` as a reference.

Never commit `.env` or expose database credentials.

## 4. Environment Variables

Required database configuration:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`

Other application settings:

- `LOCALSEO_APP_NAME`
- `LOCALSEO_ENVIRONMENT`
- `LOCALSEO_API_V1_PREFIX`

Database defaults:

- Host: `127.0.0.1`
- Port: `5432`

Authentication and security secrets must be configured through the application's environment settings.

Never expose JWT secrets, database passwords, or Google OAuth credentials.

## 5. PostgreSQL and Redis

Start PostgreSQL:

```bash
docker compose up -d db
```

Check container status:

```bash
docker compose ps
```

Stop PostgreSQL without deleting its data:

```bash
docker compose stop db
```

Redis is used for caching and background task infrastructure.

Celery is configured to execute background tasks using Redis.

## 6. Database Migrations

Check the current migration:

```bash
alembic current
```

Generate a migration after changing SQLAlchemy models:

```bash
alembic revision --autogenerate -m "describe your change"
```

Apply migrations:

```bash
alembic upgrade head
```

PostgreSQL must be running before executing migration commands.

## 7. Run FastAPI

Start the development server:

```bash
uvicorn app.main:app --reload --port 8000
```

API URL: http://localhost:8000

Swagger documentation: http://localhost:8000/docs

## 8. Implemented API Foundation

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome response |
| GET | `/api/v1/health` | Application health check |
| POST | `/api/v1/organizations` | Create organization |

Organization creation example:

```json
{
  "name": "DJ Solution",
  "slug": "dj-solution"
}
```

Responses:

- `201`: Organization created.
- `409`: Organization slug already exists.
- `422`: Request validation failed.

Authentication, user, organization membership, and authorization APIs are implemented as part of Phase 3. Refer to Swagger documentation for the current endpoint definitions.

## 9. Authentication and Authorization

Implemented in Phase 3.

### Authentication

- User registration
- User login
- Argon2 password hashing
- JWT access token authentication
- Refresh token rotation
- Refresh token revocation
- Authentication dependencies
- Current-user endpoint

### Multi-tenancy

- Organization model
- Organization membership model
- Organization membership management
- Tenant-level authorization
- Member management
- Ownership transfer

### Role-Based Access Control

Supported roles:

| Role | Purpose |
|---|---|
| Owner | Organization ownership |
| Admin | Organization administration |
| Member | Organization membership |
| Viewer | Read-oriented access |

## 10. Background Processing

Redis and Celery infrastructure is implemented.

- Redis connectivity and health verification
- Celery application configuration
- Background health task
- Task execution verification

Future background processing will support Google Business Profile synchronization, review processing, analytics, and other scheduled operations.

## 11. Automated Testing

Run backend tests:

```bash
pytest -v
```

Run lint checks:

```bash
ruff check app tests
```

Run Python compilation validation:

```bash
python -m compileall -q app
```

## 12. Security

- Keep credentials in environment variables.
- Never commit `.env`.
- Use Argon2 password hashing.
- Protect JWT signing secrets.
- Store refresh tokens securely.
- Protect Google OAuth credentials.
- Encrypt stored Google OAuth refresh tokens.
- Enforce tenant-level authorization.
- Validate organization membership and roles.
- Require authorization before publishing content or modifying business profiles.

## 13. Development Status

| Phase | Description | Status |
|---|---|---|
| Phase 0 | Foundation and Requirements | Completed |
| Phase 1 | Frontend Foundation | Completed |
| Phase 2 | Backend Foundation | Completed |
| Phase 3 | Authentication and Multi-tenancy | Completed |
| Phase 4 | Google Business Profile Integration | Planned |

### Latest Backend Validation

- Pytest: 153 passed
- Ruff: All checks passed
- Python compileall: Passed
- Alembic migration: Applied successfully
- Latest migration revision: `6c625aebf766`
- Git working tree: Clean at last verification

## 14. Upcoming Development

### Phase 4 — Google Business Profile Integration

Planned features:

- Google Cloud project and API access verification
- Google OAuth 2.0 integration
- Secure token storage and refresh
- Google account discovery
- Business location discovery
- Organization-to-Google account connection
- Business information synchronization
- API quota and retry handling
- Synchronization status and logs

Only officially supported Google Business Profile APIs will be used. Live integration depends on Google API access approval and quota availability.

### Future Features

- Business and services management
- Review management
- Google Business Profile posts
- AI content generation
- Local SEO auditing
- Rank tracking
- Competitor analysis
- Analytics and reporting
- Automation and billing

## 15. Project Documentation

Refer to the root `docs/` directory for:

- Master roadmap
- Product requirements
- Technical architecture
- Database design
- API documentation
- Google API integration
- AI architecture
- Security and compliance
- Testing strategy
- Deployment guide
- Development progress
- Phase 3 authentication documentation
- Phase 4 Google Business Profile integration plan

## 16. Git Repository

Repository:

https://github.com/manisandy2/local-seo-gmb.git

Main development branch: `main`

Latest documentation commit: `2a25f80`

---

**Project:** LocalSEO AI
**Component:** Backend
**Framework:** FastAPI
**Current Development Phase:** Phase 4 — Google Business Profile Integration
**Last Updated:** 2026-12-11
