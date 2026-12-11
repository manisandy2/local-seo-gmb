# Phase 4 — Google Business Profile Integration

**Project:** LocalSEO AI
**Phase:** 4
**Status:** Planned
**Estimated Duration:** 3 weeks
**Prerequisite:** Phase 0–3 completed

---

## 1. Objective

Integrate LocalSEO AI with official Google Business Profile APIs.

Users must be able to connect their Google accounts, discover business accounts and locations, and synchronize supported business information.

Only officially supported Google APIs will be used. Scraping Google Search or Maps is not an alternative.

## 2. Prerequisites

- Google Cloud project.
- Google Business Profile API access approval.
- Required API enablement.
- OAuth 2.0 credentials.
- Approved API quota.
- Authorized Google test account.
- Configured development callback URL.

Important: Creating a Google Cloud project does not automatically grant Business Profile API access.

## 3. Technology

Backend:
- FastAPI
- Python
- SQLAlchemy 2
- PostgreSQL
- Redis
- Celery
- Google OAuth 2.0
- Google API Python Client or supported HTTP clients

Frontend:
- React 19
- Vite 8
- Tailwind CSS 4

## 4. Google API Integration

Candidate API capabilities:

- Account Management API
- Business Information API
- Reviews API
- Local Posts functionality, subject to current API availability
- Business Profile Performance API
- Notifications API and Pub/Sub, if required

Each API capability must be verified against current Google documentation and the project's approved access.

## 5. OAuth 2.0 Architecture

Expected authorization flow:

1. User signs in to LocalSEO AI.
2. User selects Connect Google Business Profile.
3. Backend generates an OAuth authorization URL.
4. Frontend redirects the user to Google.
5. User grants the requested permissions.
6. Google redirects to the backend callback.
7. Backend validates OAuth state.
8. Backend exchanges the authorization code.
9. Backend securely stores the token information.
10. Backend retrieves Google accounts and locations.
11. User selects locations to synchronize.
12. Backend creates synchronization jobs.

Security requirements:

- Authorization-code flow.
- Validate OAuth state.
- Use PKCE where supported and appropriate.
- Keep Google client secrets server-side.
- Encrypt refresh tokens at rest.
- Never expose refresh tokens to the frontend.
- Support token refresh and revocation.
- Support disconnecting Google accounts.
- Request only necessary permissions.

## 6. Backend Architecture

Suggested modules:

backend/app/integrations/google/
- __init__.py
- config.py
- oauth.py
- client.py
- exceptions.py
- capabilities.py

backend/app/integrations/google/adapters/
- __init__.py
- base.py
- mock.py
- live.py

backend/app/services/google/
- __init__.py
- account_service.py
- location_service.py
- sync_service.py

backend/app/api/v1/endpoints/
- google_oauth.py
- google_accounts.py
- google_locations.py

backend/app/workers/tasks/
- google_sync.py

These are proposed paths. Review the existing repository before creating files.

## 7. Adapter Pattern

Define interfaces for:

- Account listing.
- Location listing.
- Business information retrieval.
- Business information updates.
- Review retrieval.
- Review responses.
- Local posts.
- Performance metrics.
- Notifications.

Implement:

1. Base adapter interface.
2. Mock adapter for automated tests.
3. Live adapter for approved API capabilities.

Adapters must expose capability flags. Unsupported operations must return explicit unsupported status rather than pretending to succeed.

## 8. Database Design

Review existing models before adding new tables.

Potential entities:

### GoogleConnection
- id
- organization_id
- connected_by_user_id
- google_account_identifier
- encrypted_refresh_token
- granted_scopes
- connection_status
- connected_at
- last_refreshed_at
- disconnected_at

### GoogleLocation
- id
- organization_id
- google_connection_id
- google_location_identifier
- location_name
- address
- synchronization_status
- last_synced_at

### GoogleSyncLog
- id
- organization_id
- google_connection_id
- sync_type
- status
- started_at
- completed_at
- error_code
- error_message

All organization-owned records must enforce tenant isolation.

Never store plaintext refresh tokens.

## 9. API Endpoints

Proposed endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /api/v1/google/oauth/connect | Start OAuth |
| GET | /api/v1/google/oauth/callback | OAuth callback |
| GET | /api/v1/google/accounts | List accounts |
| GET | /api/v1/google/locations | List locations |
| POST | /api/v1/google/sync | Start synchronization |
| GET | /api/v1/google/sync/status | Check synchronization |
| DELETE | /api/v1/google/connections/{id} | Disconnect account |

All endpoints require authentication and organization-level authorization where applicable.

## 10. Synchronization

Use Celery for background synchronization.

Requirements:

- Pagination support.
- Idempotent synchronization.
- Duplicate prevention.
- Retry transient failures.
- Exponential backoff with jitter.
- Rate-limit handling.
- Sync status tracking.
- Structured logging.
- Tenant-aware task execution.

Do not retry permanent authorization or validation errors indefinitely.

## 11. Frontend Requirements

Create a Google Business Profile integration interface containing:

- Connect Google account button.
- OAuth connection status.
- Connected Google account information.
- Account selection.
- Location selection.
- Synchronization action.
- Synchronization progress.
- Last synchronization timestamp.
- Error and reconnect states.
- Disconnect action.

The interface must never expose sensitive OAuth credentials.

## 12. Security and Compliance

- Enforce organization-level access control.
- Validate OAuth state.
- Encrypt credentials at rest.
- Protect OAuth callback endpoints.
- Avoid logging access or refresh tokens.
- Support token revocation.
- Support user disconnection.
- Follow Google API terms and data policies.
- Review applicable retention and deletion requirements.

## 13. Testing Strategy

### Unit Tests
- OAuth state validation.
- Token lifecycle.
- Adapter behavior.
- Capability detection.
- Pagination.
- Error mapping.

### Integration Tests
- Mock OAuth exchange.
- Account retrieval.
- Location retrieval.
- Synchronization.
- Duplicate prevention.
- Token refresh.
- Revoked access.

### Security Tests
- Unauthorized access.
- Cross-tenant access.
- Invalid OAuth state.
- Expired credentials.
- Organization permission checks.

Live integration tests must use an authorized test account.

## 14. Phase 4 Deliverables

- Google adapter interfaces.
- Mock adapter and fixtures.
- Live adapter for approved capabilities.
- OAuth integration.
- Account discovery.
- Location discovery.
- Business information synchronization.
- Token refresh and revocation.
- Quota and retry handling.
- Synchronization logs.
- Integration status UI.
- Automated tests.
- Updated project documentation.

## 15. Exit Criteria

Phase 4 can be approved only when:

- [ ] Google Business Profile API access is confirmed.
- [ ] Authorized test account connects successfully.
- [ ] OAuth state validation works.
- [ ] Tokens are securely stored.
- [ ] Token refresh and revocation work.
- [ ] Accounts and locations are retrieved.
- [ ] Supported data synchronizes successfully.
- [ ] Cross-tenant access is prevented.
- [ ] Quota and revoked-access errors are handled.
- [ ] Mock and integration tests pass.
- [ ] Google terms and data policies are reviewed.
- [ ] Documentation is updated.
- [ ] Git changes are committed and pushed.
- [ ] User approves Phase 4 completion.

## 16. Official Google References

- https://developers.google.com/my-business
- https://developers.google.com/my-business/content/prereqs
- https://developers.google.com/my-business/content/implement-oauth
- https://developers.google.com/my-business/content/policies
- https://developers.google.com/identity/protocols/oauth2/policies

Always verify current API availability, access requirements and policies before implementation.

---

## Phase Status

Phase 4 is documented and awaiting implementation.

No live Google integration is claimed until API access and successful authorized testing are verified.
