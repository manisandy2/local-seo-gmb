# LocalSEO AI

AI-powered Google Business Profile management and Local SEO SaaS platform.

LocalSEO AI is a multi-tenant SaaS application designed to help businesses manage their Google Business Profiles, reviews, posts, local SEO performance, and AI-powered content workflows.

## Project Status

| Phase | Description | Status |
|---|---|---|
| Phase 0 | Foundation and Requirements | Completed |
| Phase 1 | UI/UX and Frontend Foundation | Completed |
| Phase 2 | FastAPI Backend Foundation | Completed |
| Phase 3 | Authentication and Multi-tenancy | Completed |
| Phase 4 | Google Business Profile Integration | Planned |
| Phase 5–11 | Remaining Product Features | Planned |

See the [Development Progress](docs/14_DEVELOPMENT_PROGRESS.md) for detailed status.

## Technology Stack

### Backend
- Python
- FastAPI
- SQLAlchemy 2
- PostgreSQL 16
- Alembic
- Redis
- Celery
- JWT authentication
- Argon2 password hashing

### Frontend
- React 19
- Vite 8
- Tailwind CSS 4
- React Router 7
- Lucide React

### Development Environment
- Windows 11
- WSL Ubuntu
- Docker Desktop
- Git and GitHub

## Project Structure

```text
localseo-ai/
├── backend/
│   ├── alembic/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── schemas/
│   │   └── services/
│   ├── tests/
│   ├── requirements.txt
│   └── README.md
├── frontend/
│   └── README.md
├── docs/
│   ├── 00_MASTER_ROADMAP.md
│   ├── 01_PROJECT_OVERVIEW.md
│   ├── 02_PRODUCT_REQUIREMENTS.md
│   ├── 03_TECHNICAL_ARCHITECTURE.md
│   ├── 04_DATABASE_DESIGN.md
│   ├── 05_API_DOCUMENTATION.md
│   ├── 06_GOOGLE_API_INTEGRATION.md
│   ├── 07_AI_ARCHITECTURE.md
│   ├── 08_SECURITY_AND_COMPLIANCE.md
│   ├── 09_UI_UX_GUIDELINES.md
│   ├── 10_DEVELOPMENT_ROADMAP.md
│   ├── 11_TESTING_STRATEGY.md
│   ├── 12_DEPLOYMENT_GUIDE.md
│   ├── 13_CHANGELOG.md
│   ├── 14_DEVELOPMENT_PROGRESS.md
│   ├── 15_PHASE3_AUTHENTICATION.md
│   └── 16_PHASE4_GBP_INTEGRATION.md
├── scripts/
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/manisandy2/local-seo-gmb.git
cd localseo-ai
```

### 2. Backend setup

```bash
cd backend

python3 -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt
```

Configure the backend environment using `backend/.env.example`.

### 3. Start database services

From the backend directory:

```bash
docker compose up -d db
```

Start Redis according to the configured development environment.

### 4. Apply database migrations

```bash
cd ~/localseo-ai/backend
source .venv/bin/activate

alembic upgrade head
```

### 5. Start the backend

```bash
uvicorn app.main:app --reload --port 8000
```

Backend: http://localhost:8000

Swagger API documentation: http://localhost:8000/docs

### 6. Start the frontend

Open another terminal:

```bash
cd ~/localseo-ai/frontend

npm install
npm run dev
```

Use the local URL printed by Vite.

For additional backend and frontend setup instructions, see their respective README files.

## Implemented Features

### Foundation
- FastAPI application architecture
- React frontend foundation
- PostgreSQL database integration
- SQLAlchemy database configuration
- Alembic migrations
- Redis integration
- Celery application and background task infrastructure
- Centralized logging
- Centralized error handling
- Request ID middleware

### Authentication and Multi-tenancy
- User registration and login
- Argon2 password hashing
- JWT access tokens
- Refresh token rotation and revocation
- Authentication dependencies
- Current-user endpoint
- Organization management
- Organization membership management
- Role-based access control
- Owner, admin, member, and viewer roles
- Member management and ownership transfer
- Tenant-level authorization

## Testing and Code Quality

Run backend tests:

```bash
cd ~/localseo-ai/backend
source .venv/bin/activate

pytest -v
```

Run Ruff:

```bash
ruff check app tests
```

Run Python compilation checks:

```bash
python -m compileall -q app
```

Latest recorded Phase 3 validation:
- Pytest: 153 passed
- Ruff: passed
- Compileall: passed
- Alembic migration: applied successfully

## Phase 4 — Google Business Profile Integration

The next development phase will introduce:

- Google Cloud project and API access verification
- Google OAuth 2.0
- Secure OAuth token storage
- Google account discovery
- Business location discovery
- Google Business Profile synchronization
- API quota and retry handling
- Synchronization logs and status UI

**Important integration dependency:** Creating a Google Cloud project does not automatically grant Google Business Profile API access. API approval and quota availability must be verified before live integration.

Only officially supported Google APIs will be used. Google Search and Maps scraping will not be used as a substitute.

## Security

- Never commit `.env` files.
- Keep database credentials and application secrets protected.
- Secure JWT signing keys.
- Protect Google OAuth credentials.
- Encrypt stored OAuth refresh tokens.
- Enforce organization-level tenant isolation.
- Apply role-based authorization to protected operations.
- Require authorization before modifying business profiles or publishing content.

## Project Documentation

Start with the complete roadmap:

[docs/00_MASTER_ROADMAP.md](docs/00_MASTER_ROADMAP.md)

Important documents:

- [Product Requirements](docs/02_PRODUCT_REQUIREMENTS.md)
- [Technical Architecture](docs/03_TECHNICAL_ARCHITECTURE.md)
- [Database Design](docs/04_DATABASE_DESIGN.md)
- [API Documentation](docs/05_API_DOCUMENTATION.md)
- [Google API Integration](docs/06_GOOGLE_API_INTEGRATION.md)
- [Security and Compliance](docs/08_SECURITY_AND_COMPLIANCE.md)
- [Testing Strategy](docs/11_TESTING_STRATEGY.md)
- [Development Progress](docs/14_DEVELOPMENT_PROGRESS.md)
- [Phase 3 Authentication](docs/15_PHASE3_AUTHENTICATION.md)
- [Phase 4 Integration Plan](docs/16_PHASE4_GBP_INTEGRATION.md)

## Git Repository

Repository: https://github.com/manisandy2/local-seo-gmb

Main branch: `main`

## Development Approach

- Follow the approved master roadmap.
- Complete one phase at a time.
- Implement and test before marking features complete.
- Update documentation after each phase.
- Commit and push verified changes.
- Obtain approval before moving to the next phase.

---

**Project:** LocalSEO AI
**Application:** Multi-tenant Local SEO SaaS
**Backend:** FastAPI
**Frontend:** React
**Current Phase:** Phase 4 — Google Business Profile Integration
**Last Updated:** 2026-12-11
