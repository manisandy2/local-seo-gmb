# 12 — Deployment Plan

## Local
WSL Ubuntu + Docker Compose. Services planned: frontend, backend, worker, scheduler, PostgreSQL, Redis.

## Staging
Separate cloud project and OAuth client, separate database, restricted test users, HTTPS domain, managed secrets, error monitoring.

## Production
- Frontend: Cloudflare Pages or equivalent static hosting.
- Backend and Celery: persistent Docker-compatible compute.
- PostgreSQL: managed PostgreSQL with automated backups.
- Redis: managed Redis or secured private instance.
- Object storage: only when media/report storage is implemented.
- Monitoring: structured logs, metrics, uptime and error alerts.

## Release requirements
- Health/readiness endpoints.
- Database migration plan.
- Backup and restore procedure.
- Rollback plan.
- Secret rotation process.
- Resource and cost monitoring.
- Security and OAuth policy review.

Cloudflare Pages is suitable for the frontend; do not assume it is the right host for persistent FastAPI/Celery workers.
