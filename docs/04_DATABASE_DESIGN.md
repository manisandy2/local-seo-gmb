# 04 — Database Design

## Core entities
- users
- organizations
- organization_memberships
- subscriptions
- google_connections
- google_accounts
- businesses
- business_locations
- business_services
- reviews
- review_responses
- posts
- keywords
- rank_snapshots
- competitors
- seo_audits
- seo_recommendations
- analytics_snapshots
- automation_rules
- automation_runs
- ai_generations
- audit_logs

## Relationship outline
- Organization has many memberships, businesses, locations, and subscription records.
- User has many organization memberships.
- Business has many locations and services.
- Location may map to an external Google location resource.
- Location has many synchronized reviews and post records.
- Keyword has many rank snapshots.
- SEO audit has many recommendations.
- Automation rule has many runs.

## Required conventions
- UUID primary keys for internal records.
- `organization_id` on every tenant-owned row.
- Foreign keys and unique constraints.
- `created_at`, `updated_at`; `deleted_at` only where soft deletion is justified.
- Store external resource names separately from internal IDs.
- Store sync cursor/status/last_synced_at.
- Encrypt OAuth refresh tokens using a managed key or application envelope encryption.
- Never store access tokens in browser storage.

## Tenant isolation
Every repository query for tenant-owned data must include organization scope. Add negative tests proving cross-tenant reads and writes are rejected. Consider PostgreSQL row-level security as defense in depth after application-level policies are established.

## Phase 0 note
This is a conceptual model. Detailed columns, constraints, indexes, and Alembic migrations are designed in the relevant implementation phase.
