# 08 — Security and Compliance

## Identity and access
- Secure password hashing (Argon2id or bcrypt with current parameters).
- Short-lived access tokens and rotating refresh tokens.
- RBAC plus organization-level resource authorization.
- OAuth state validation and secure redirect URI allowlists.
- Session revocation and account recovery controls.

## Secrets
- Never commit `.env` files.
- Keep Google client secrets, database credentials, and AI keys on the server.
- Encrypt OAuth refresh tokens at rest.
- Use a secrets manager in staging/production.
- Rotate credentials after suspected exposure.

## Application security
- HTTPS only outside local development.
- CORS allowlist.
- CSRF protection where cookie-based authentication is used.
- Rate limits and abuse controls.
- Input validation and output encoding.
- SQL parameterization through ORM.
- File upload size/type validation and malware scanning where uploads are introduced.
- Dependency and container scanning.

## Privacy and governance
- Data minimization.
- User data export and deletion workflows.
- Retention schedules.
- Audit logs for account connection and business mutations.
- Clear privacy policy and terms.
- Consent and authorization records.
- Follow Google API Services User Data Policy and applicable local law.

## AI safety
- Treat retrieved text as untrusted.
- Validate structured output.
- Prevent prompt injection from reviews and web pages.
- Require approval before publishing.
- Record who approved and executed an action.

## Release gates
No production release until security review, tenant isolation tests, OAuth policy review, backup/restore test, and incident response procedures are complete.
