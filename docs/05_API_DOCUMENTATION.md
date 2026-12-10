# 05 — API Contract Plan

## Base path
`/api/v1`

## Planned route groups
- `/auth`
- `/users`
- `/organizations`
- `/members`
- `/google/connections`
- `/google/accounts`
- `/businesses`
- `/locations`
- `/services`
- `/reviews`
- `/review-responses`
- `/posts`
- `/seo/audits`
- `/keywords`
- `/rankings`
- `/competitors`
- `/analytics`
- `/automations`
- `/reports`
- `/admin`

## Contract standards
- Use plural nouns for collections.
- Use HTTP status codes consistently.
- Validate all input with Pydantic.
- Return stable internal IDs; do not expose secrets.
- Include pagination metadata for list endpoints.
- Use UTC timestamps in ISO 8601.
- Include request/correlation IDs in logs.
- Document authorization requirements in OpenAPI.
- Version breaking changes under a new API prefix.

## Error shape proposal
```json
{
  "error": {
    "code": "RESOURCE_NOT_FOUND",
    "message": "The requested resource was not found.",
    "request_id": "correlation-id"
  }
}
```

## Phase 0 note
No endpoints are implemented in this phase.
