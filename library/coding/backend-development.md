---
name: backend-development
group: programming-software-engineering
description: "Builds server-side features: service layers, transactions, queries, migrations, background jobs and observability. Pick it for backend work that spans API, data and reliability concerns."
keywords_th: ["พัฒนา backend", "เขียนหลังบ้าน", "transaction ฐานข้อมูล", "background job", "n+1 query", "migration ฐานข้อมูล", "บริการ api"]
keywords_en: ["backend service", "business logic layer", "database transactions", "n+1 queries", "background jobs", "message queue", "health endpoint", "connection pool"]
related: ["api-design", "database-design", "software-architecture", "fullstack-development"]
defers_to: ["engineering-core", "tdd"]
---
# backend-development

## When to use
- Implementing a feature that touches handlers, business rules and persistence.
- Adding an asynchronous job or queue consumer that must survive retries.
- Fixing slow endpoints caused by query patterns or pool exhaustion.

## When NOT to use
- The work is a schema-only redesign: use `database-design`.
- The work is browser UI: use `frontend-development`.

## Procedure
1. Identify the runtime, framework, database and existing layering (handler, service, repository); keep that structure.
2. Write acceptance cases first, including failure paths, then define the request and response shapes.
3. Enforce authorization on every resource access by owner or tenant, not just authentication, to prevent IDOR.
4. Wrap multi-step writes in one transaction with a stated isolation level; never call external services inside an open transaction.
5. Check query plans (`EXPLAIN`) and remove N+1 patterns with joins or batched fetches; add indexes only with evidence.
6. Ship schema changes as expand-then-contract migrations so old and new code versions can coexist.
7. Make queue consumers idempotent (dedupe key) and bound retries with a dead-letter path.
8. Add structured logs with a correlation ID, a health endpoint, and timeouts on every outbound call; run integration tests against a real database engine.

## Output
Code diff, migration scripts, tests, and a short runbook note covering new config, jobs and rollback steps.

## Verify
- Migration applies and rolls back on a copy of realistic data.
- A request using another tenant's ID returns 403 or 404.
- Re-delivering the same message produces no duplicate side effect.
