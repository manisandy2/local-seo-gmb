# 06 — Google Business Profile Integration Plan

## Strategy
Use official Google Business Profile APIs and OAuth authorization. Do not scrape Google Search or Maps as a replacement for API access.

## Candidate API families
- Account Management API
- Business Information API
- Reviews API
- Local Posts functionality, subject to current API availability
- Business Profile Performance API
- Notifications API / Pub/Sub where supported and needed
- Google Search Console API for website search data (separate product/API)

## Access gate
API enablement, access approval, OAuth configuration, and usable quota must be verified before promising live functionality. A successful Cloud project setup does not by itself guarantee GBP API access.

## OAuth principles
- Use the documented business management scope only when the feature requires it.
- Use server-side authorization-code flow.
- Validate `state`; use PKCE where supported/appropriate.
- Keep client secrets and refresh tokens server-side.
- Encrypt refresh tokens at rest.
- Implement revocation and disconnect flows.
- Request only scopes needed for user-selected functionality.
- Maintain separate development, staging, and production Google Cloud projects and OAuth clients.

## Adapter design
Define provider interfaces for account listing, location listing, business information, reviews, responses, posts, performance metrics, and notifications. Each adapter must expose capability flags because availability can vary.

## Reliability
- Rate-limit requests.
- Retry transient errors with exponential backoff and jitter.
- Do not retry permanent authorization or validation errors indefinitely.
- Respect pagination and field masks.
- Record sync status and timestamps.
- Make sync jobs idempotent.

## Data governance
Follow Google API terms, user-data policies, attribution requirements, retention limits, and deletion obligations. Re-check the current policies before each production release.

## Official references
- https://developers.google.com/my-business
- https://developers.google.com/my-business/content/prereqs
- https://developers.google.com/my-business/content/implement-oauth
- https://developers.google.com/my-business/content/policies
- https://developers.google.com/identity/protocols/oauth2/policies
