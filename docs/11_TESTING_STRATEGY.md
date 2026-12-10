# 11 — Testing Strategy

## Test layers
- Unit: pytest
- API/integration: pytest + HTTPX
- Database: isolated PostgreSQL test database
- Frontend: Vitest + Testing Library
- E2E: Playwright
- Load: Locust when endpoints stabilize
- Security: dependency scanning, Bandit, secret scanning, container scanning

## Critical scenarios
- Cross-tenant access is denied.
- OAuth state mismatch is rejected.
- Revoked Google access is handled safely.
- API quota exhaustion does not cause retry storms.
- Background jobs are idempotent.
- Duplicate webhook/notification events do not duplicate side effects.
- AI cannot publish without approval.
- Secrets never appear in API responses or logs.
- Backup restore is tested before production.

## Phase 0 validation
- Documentation files exist.
- Git repository is initialized.
- Docker and Compose are available.
- `.env` is ignored by Git.
- No credentials are committed.
