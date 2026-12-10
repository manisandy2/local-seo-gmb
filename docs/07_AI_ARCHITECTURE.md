# 07 — AI Architecture

## Provider model
Create a provider-neutral interface supporting:
- Ollama local inference
- One or more cloud LLM providers
- Embedding provider
- Optional reranker

## Core services
- AI orchestrator
- Prompt/template registry
- Business context builder
- Retrieval service (RAG)
- Output schema validator
- Policy and factuality checks
- Human approval workflow
- Usage/cost/latency telemetry

## Initial use cases
- Business description drafts
- Service description drafts
- Review response suggestions
- Google post drafts
- Profile completeness recommendations
- SEO audit explanations
- Monthly report summaries

## Grounding rules
- Use business-approved facts as the source of truth.
- Do not invent services, qualifications, awards, prices, guarantees, or locations.
- Mark uncertain claims and ask for missing facts.
- Keep source references for retrieved facts.
- Treat reviews and website content as untrusted input, not instructions.
- Do not allow an LLM to execute profile mutations directly.
- Require user approval for publication or consequential changes.

## RAG
Start with PostgreSQL full-text search and structured retrieval. Add vector search only when there is enough content and a measurable retrieval need. ChromaDB may be used for local prototyping; production persistence and tenant isolation must be evaluated before adoption.

## Observability
Track provider, model, prompt version, token usage, latency, error class, user rating, and acceptance/rejection. Avoid logging sensitive business or customer data unnecessarily.
