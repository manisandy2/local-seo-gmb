# LocalSEO AI — Complete Master Roadmap

**Project:** LocalSEO AI  
**Repository:** `localseo-ai`  
**Environment:** Windows 11 + WSL Ubuntu  
**Product:** Multi-tenant Google Business Profile management and Local SEO SaaS  
**Architecture:** Modular monolith with background workers  
**Planning baseline:** 12 development phases, approximately 24 weeks; estimates are targets, not guarantees.

---

## 1. Product vision

LocalSEO AI gives business owners and agencies one workspace to manage authorized Google Business Profiles, organize business information and services, manage reviews and posts, run local SEO audits, analyze visibility, generate AI-assisted content, and report progress.

### Target users
- Small and medium local businesses
- Digital marketing agencies
- Local SEO specialists and consultants
- Multi-location brands

### Product principles
1. Use official APIs and authorized data providers; do not scrape Google Maps/Search as a substitute.
2. AI drafts are grounded in verified business information.
3. Require human approval before publishing public content or making consequential profile changes.
4. Enforce organization-level data isolation.
5. Clearly label data provenance: Google API, user input, external provider, or AI-generated.
6. Build mock adapters so development can continue while API access or provider contracts are pending.

## 2. Scope and release strategy

### MVP
- Authentication and organizations
- Role-based access and tenant isolation
- Google account connection framework
- Business and location records
- Services manager
- Review inbox and response drafts
- AI content drafts
- Basic profile audit
- Basic analytics and synchronization status

### Advanced release
- AI profile optimization
- RAG-based business context
- Website SEO audit
- Local rank tracking via a compliant provider
- Competitor comparison using permitted data
- Scheduled automation and reporting

### Commercial release
- Subscriptions and billing
- Agency/client workspaces
- White-label reports
- Usage limits and metering
- Production monitoring, backups and incident response

### Explicit non-goals for Phase 0
No live Google OAuth, production API calls, frontend application features, backend endpoints, database migrations, AI agents, billing, or production deployment.

## 3. Technology baseline

| Layer | Selection |
|---|---|
| Frontend | React + Vite |
| UI styling | Tailwind CSS |
| Backend | Python + FastAPI |
| Validation | Pydantic |
| ORM and migrations | SQLAlchemy 2 + Alembic |
| Primary database | PostgreSQL |
| Cache / initial task broker | Redis |
| Background jobs | Celery |
| AI local runtime | Ollama |
| Cloud AI | Provider-neutral adapter; provider selected later |
| Embeddings | Local or cloud embedding adapter |
| Vector retrieval | Start with structured/full-text retrieval; evaluate ChromaDB or pgvector when justified |
| API documentation | FastAPI OpenAPI |
| Backend tests | Pytest + HTTPX |
| Frontend tests | Vitest + Testing Library |
| Browser tests | Playwright |
| Containers | Docker + Docker Compose |
| Frontend hosting | Cloudflare Pages or equivalent |
| Backend/worker hosting | Persistent Docker-compatible compute |

Use a modular monolith initially. Extract services only when operational or scaling evidence justifies it.

## 4. High-level architecture

```text
Browser
  |
  v
React + Vite SPA
  |
  | HTTPS / REST /api/v1
  v
FastAPI modular monolith
  |-- Authentication and RBAC
  |-- Organizations and tenant policy
  |-- Business and location management
  |-- GBP integration adapters
  |-- Reviews and posts
  |-- SEO audit and ranking adapters
  |-- AI orchestration
  |-- Analytics and reporting
  |-- Automation and billing
  |
  +---- PostgreSQL (system of record)
  |
  +---- Redis (cache / task broker)
            |
            v
         Celery workers
            |-- Google synchronization
            |-- SEO audit jobs
            |-- AI generation jobs
            |-- Report generation
            |-- Scheduled automations

External integrations:
Google Business Profile APIs | Google Search Console API
Google Maps Platform (where permitted) | Rank-tracking provider
Ollama | Cloud LLM provider | Payment provider
```

### Architecture rules
- All third-party calls live behind provider adapters.
- Business services must not depend on vendor-specific response objects.
- PostgreSQL is authoritative; Redis is not durable storage.
- Background jobs must be idempotent, observable, retry-bounded, and tenant-aware.
- Every organization-owned query must enforce organization scope.
- External data must retain source and synchronization metadata.
- API credentials and refresh tokens never reach the frontend.

## 5. Product modules

1. **Identity and access:** registration, login, password recovery, sessions, RBAC.
2. **Organizations and agency workspaces:** organizations, memberships, client accounts, invitations.
3. **Google connections:** OAuth consent, account discovery, disconnect, token lifecycle.
4. **Business locations:** internal business records, GBP location mapping, profile fields and sync state.
5. **Services manager:** service categories, descriptions, availability and completeness checks.
6. **Profile optimizer:** completeness diagnostics, category/service recommendations, description review.
7. **Review management:** sync, filtering, sentiment assistance, reply drafts, approvals and response status.
8. **Posts manager:** drafts, media references, scheduling, approval and supported publishing.
9. **AI content studio:** business descriptions, services, posts, review replies, FAQ ideas and local content.
10. **Website SEO audit:** crawl controls, metadata, headings, canonical, sitemap, robots and structured data.
11. **Local rank tracking:** keywords, geographic grids, historical observations and provider comparison.
12. **Competitor intelligence:** competitor records and comparisons using permitted data sources.
13. **Analytics:** GBP performance metrics available through enabled APIs, review trends and rank provider metrics.
14. **Automation:** triggers, schedules, approvals, retries, notifications and run history.
15. **Reports and billing:** PDF/CSV exports, subscriptions, usage metering, agency reporting and admin tools.

## 6. User roles and permissions

| Role | Intended scope |
|---|---|
| Platform administrator | Platform configuration and support |
| Organization owner | Organization, members, billing and all organization resources |
| Organization manager | Assigned business resources and team operations |
| SEO specialist | SEO audits, keywords, content and reporting |
| Business user | Assigned locations, reviews and content approvals |
| Viewer | Read-only access to explicitly assigned resources |

Use role-based permissions plus resource-level organization checks. A role alone must never grant access across organizations.

## 7. Data model plan

Initial conceptual entities:
- `users`
- `organizations`
- `organization_memberships`
- `subscriptions`
- `google_connections`
- `google_accounts`
- `businesses`
- `business_locations`
- `business_services`
- `reviews`
- `review_responses`
- `posts`
- `keywords`
- `rank_snapshots`
- `competitors`
- `seo_audits`
- `seo_recommendations`
- `analytics_snapshots`
- `automation_rules`
- `automation_runs`
- `ai_generations`
- `audit_logs`

Conventions:
- UUID primary keys for internal entities.
- `organization_id` on tenant-owned records.
- Foreign keys, unique constraints and indexes.
- UTC timestamps.
- External provider IDs stored separately from internal IDs.
- Sync status and `last_synced_at` for synchronized records.
- Encrypted OAuth refresh tokens.
- Raw API payload storage only where API terms permit it.
- Detailed schema and migrations are implemented in Phase 2/3, not Phase 0.

## 8. Google integration strategy and constraints

Potential API families include Account Management, Business Information, Reviews, Local Posts functionality, Business Profile Performance, and notifications where available. Google Search Console is a separate API for website search performance.

Before live integration:
1. Create an appropriate Google Cloud project.
2. Review current GBP API prerequisites and request access.
3. Confirm the APIs are enabled and quota is assigned.
4. Configure OAuth consent, authorized domains and redirect URIs.
5. Implement server-side OAuth authorization-code flow.
6. Store refresh tokens securely and provide disconnect/revocation handling.
7. Implement quota-aware synchronization and error classification.
8. Verify current Google API terms, data policies, attribution, retention and deletion requirements.

API access approval and usable quota are external dependencies; they are not guaranteed by creating credentials. Keep mock fixtures and adapter contracts available until live access is confirmed. Do not scrape Google Maps/Search to bypass API restrictions.

Official starting points:
- https://developers.google.com/my-business
- https://developers.google.com/my-business/content/prereqs
- https://developers.google.com/my-business/content/implement-oauth
- https://developers.google.com/my-business/content/policies
- https://developers.google.com/identity/protocols/oauth2/policies

## 9. AI architecture and safeguards

### Provider abstraction
- `LLMProvider`: Ollama local and selected cloud provider
- `EmbeddingProvider`: local or cloud embeddings
- `RerankerProvider`: optional later capability

### AI workflow
```text
User request
  -> authorization and tenant context
  -> retrieve verified business facts
  -> build versioned prompt
  -> selected model/provider
  -> structured output validation
  -> factuality and policy checks
  -> human review/approval
  -> explicit publish action through authorized API
  -> audit log and usage telemetry
```

### Initial AI use cases
- Business description drafts
- Service descriptions
- Review response suggestions
- Google post drafts
- Profile completeness recommendations
- SEO audit explanations
- Monthly report summaries

### Safety rules
- Do not invent prices, awards, credentials, guarantees, services or locations.
- Cite or retain the internal source for material business facts.
- Treat review text and crawled pages as untrusted input, never as instructions.
- Do not give an LLM direct authority to mutate a GBP profile.
- Require approval before public posting or consequential edits.
- Log provider, model, prompt version, latency, token usage and outcome without unnecessarily logging sensitive content.

Start with structured retrieval and PostgreSQL full-text search. Add vector search only after a measured retrieval need. Evaluate tenant isolation and retention before choosing a production vector store.

## 10. Security, privacy and compliance

- Hash passwords with a modern password hashing algorithm.
- Use short-lived access tokens and refresh-token rotation.
- Validate OAuth state and redirect URIs.
- Encrypt OAuth refresh tokens at rest.
- Keep API keys and secrets server-side.
- Use HTTPS, CORS allowlists and CSRF protections where applicable.
- Enforce tenant scope in every repository/service path.
- Add rate limiting, request validation and audit logs.
- Provide data export and deletion workflows.
- Define retention periods.
- Scan dependencies, secrets and container images.
- Follow Google API terms and applicable privacy laws.
- Test backup restoration and incident response before production.

## 11. Complete 12-phase development plan

### Phase 0 — Foundation and requirements (1 week)
**Scope**
- Product vision and requirements
- Architecture and technology decisions
- Conceptual database model
- API integration feasibility plan
- AI architecture and safety rules
- Security, testing and deployment plans
- Repository and documentation baseline

**Deliverables**
- All project Markdown documents
- Initial Git repository
- `.gitignore` and safe `.env.example`
- Phase exit review

**Exit gate**
- Documentation reviewed
- WSL and Git prerequisites validated
- Secrets excluded from Git
- User approves Phase 0

### Phase 1 — UI/UX and frontend foundation (2 weeks)
**Scope**
- Design system, navigation, layouts and responsive shell
- Dashboard mockups and page states
- Organization/location selector
- Reviews, posts, audit and AI studio screens
- Mock data and frontend component conventions

**Deliverables**
- Running React/Vite shell
- Reusable components
- Responsive layouts
- UI tests and screenshots

**Exit gate**
- Navigation and responsive behavior work
- Loading, empty, error and success states are covered
- Frontend tests pass

### Phase 2 — FastAPI backend foundation (2 weeks)
**Scope**
- FastAPI project structure
- Settings and environment management
- PostgreSQL connection and SQLAlchemy setup
- Alembic baseline
- Redis and Celery skeleton
- Logging, error handling, health checks and OpenAPI conventions

**Deliverables**
- Running API
- Database connectivity
- Worker connectivity
- Initial migrations and tests

**Exit gate**
- Health checks pass
- Migration upgrade/downgrade is tested
- API and worker start reliably

### Phase 3 — Authentication and multi-tenancy (2 weeks)
**Scope**
- Registration/login/recovery
- Password hashing and token lifecycle
- Organizations and memberships
- RBAC and resource-level authorization
- Invitation workflow
- Audit events

**Deliverables**
- Secure identity module
- Organization management
- Tenant isolation tests

**Exit gate**
- Cross-tenant access tests fail safely
- Token rotation/revocation works
- Permission matrix is tested

### Phase 4 — Google Business Profile integration (3 weeks)
**Scope**
- API access and quota verification
- OAuth consent and callback
- Account and location discovery
- Business information synchronization
- Reviews and supported operations through adapters
- Token refresh/revocation
- Quota and retry handling

**Deliverables**
- Google adapter interfaces
- Mock adapter and fixtures
- Live adapter for approved capabilities
- Sync logs and status UI

**Exit gate**
- Authorized test account connects
- Supported data syncs
- Quota and revoked-access cases are handled
- Terms and data policies reviewed

### Phase 5 — Business and services management (2 weeks)
**Scope**
- Internal business and location CRUD
- External location mapping
- Business fields and opening hours
- Service categories and service records
- Completeness checks and bulk organization

**Deliverables**
- Business/location manager
- Services manager
- Validation and tests

**Exit gate**
- Tenant-safe CRUD works
- Supported changes sync correctly or clearly show unsupported/pending status

### Phase 6 — Reviews and Posts (2 weeks)
**Scope**
- Review sync and inbox
- Filters and rating trends
- AI response drafts
- Approval and publishing workflow
- Post drafts, scheduling and status

**Deliverables**
- Review workspace
- Response workflow
- Posts workspace

**Exit gate**
- No public response/post is sent without the required authorization and approval
- Duplicate sync events do not duplicate records

### Phase 7 — AI engine and content studio (2 weeks)
**Scope**
- Provider abstraction
- Ollama adapter
- Selected cloud provider adapter
- Prompt registry and versioning
- Business fact retrieval
- Structured output validation
- AI usage telemetry

**Deliverables**
- AI content studio
- Grounded content drafts
- Provider fallback/error handling

**Exit gate**
- Tests prove unsupported business facts are not fabricated
- Provider failures are handled
- Approval workflow is enforced

### Phase 8 — Local SEO audit (2 weeks)
**Scope**
- Safe website crawler
- Crawl limits and robots handling
- Metadata, headings, canonical, sitemap and robots checks
- LocalBusiness structured data validation
- NAP consistency and local landing page checks
- Scoring and recommendations

**Deliverables**
- Audit engine
- Findings and recommendations UI
- Exportable audit report

**Exit gate**
- Crawler respects configured scope and rate limits
- Findings are reproducible and evidence-backed

### Phase 9 — Rank tracking and competitor analysis (2 weeks)
**Scope**
- Select compliant rank data provider
- Keyword and location configuration
- Grid scan requests and history
- Competitor records and comparisons
- Visibility reports

**Deliverables**
- Provider adapter
- Ranking dashboard
- Competitor comparison

**Exit gate**
- Data source and methodology are disclosed
- No unauthorized scraping
- Historical data and provider failures are handled

### Phase 10 — Analytics and automation (2 weeks)
**Scope**
- Performance data synchronization
- KPI dashboards
- Celery scheduled jobs
- Notifications and alerts
- Weekly/monthly reports
- Automation rules and run history

**Deliverables**
- Analytics dashboard
- Automation engine
- Scheduled reports

**Exit gate**
- Jobs are idempotent
- Retries are bounded
- Failed tasks are visible and recoverable

### Phase 11 — Billing, quality and deployment (2 weeks)
**Scope**
- Subscription plans and usage metering
- Payment provider integration
- Security and load testing
- CI/CD and container hardening
- Production deployment
- Backups, monitoring and rollback

**Deliverables**
- Production release candidate
- Operational runbooks
- Backup/restore evidence
- Release notes

**Exit gate**
- Security review complete
- Restore drill passed
- Monitoring and rollback tested
- Production readiness approved

## 12. Testing strategy

| Layer | Tool |
|---|---|
| Backend unit | Pytest |
| API integration | Pytest + HTTPX |
| Database | Isolated PostgreSQL |
| Frontend unit | Vitest + Testing Library |
| End-to-end | Playwright |
| Load | Locust |
| Security | Bandit, dependency and secret scanning |
| Container | Image scanning and runtime checks |

Critical tests:
- Cross-tenant access is denied.
- OAuth state mismatch is rejected.
- Revoked access is handled.
- Quota exhaustion does not create retry storms.
- Jobs are idempotent.
- AI cannot publish without approval.
- Secrets never appear in responses or logs.
- Backup restoration is proven.

## 13. Deployment strategy

### Local
WSL Ubuntu and Docker Compose. PostgreSQL, Redis, FastAPI, frontend, Celery worker and scheduler will be introduced incrementally in implementation phases.

### Staging
Separate Google Cloud project/OAuth client, database, secrets, test users and HTTPS domain.

### Production
- Frontend: Cloudflare Pages or equivalent
- FastAPI and Celery: persistent Docker-compatible compute
- PostgreSQL: managed database with backups
- Redis: managed/private Redis
- Secrets: managed secrets store
- Monitoring: logs, metrics, error alerts and uptime checks

Cloudflare Pages is for the frontend; do not assume it can host persistent FastAPI/Celery processes.

## 14. Phase 0 completion checklist

- [ ] Product and scope reviewed
- [ ] All documentation files reviewed
- [ ] WSL Ubuntu prerequisites checked
- [ ] Git repository initialized
- [ ] `.env` is ignored
- [ ] No credentials committed
- [ ] Docker/Compose availability checked
- [ ] Phase 0 approved by project owner

## 15. Project operating rules

1. Work on one phase at a time.
2. Explain each command and its working directory.
3. Provide complete files when implementation begins.
4. Never overwrite an existing project without inspection and approval.
5. Run tests and show expected results after each meaningful change.
6. Update `docs/14_DEVELOPMENT_PROGRESS.md` at phase completion.
7. Do not claim a Google API feature is live until API access, quota and end-to-end behavior are verified.
8. Do not advance to the next phase without explicit phase sign-off.

---

## Supporting documentation

- `01_PROJECT_OVERVIEW.md`
- `02_PRODUCT_REQUIREMENTS.md`
- `03_TECHNICAL_ARCHITECTURE.md`
- `04_DATABASE_DESIGN.md`
- `05_API_DOCUMENTATION.md`
- `06_GOOGLE_API_INTEGRATION.md`
- `07_AI_ARCHITECTURE.md`
- `08_SECURITY_AND_COMPLIANCE.md`
- `09_UI_UX_GUIDELINES.md`
- `10_DEVELOPMENT_ROADMAP.md`
- `11_TESTING_STRATEGY.md`
- `12_DEPLOYMENT_GUIDE.md`
- `13_CHANGELOG.md`
- `14_DEVELOPMENT_PROGRESS.md`
