---
name: web-api-integration
group: web-development-ui-ux
description: "Connect a web frontend to REST/GraphQL or third-party APIs with typed clients, CORS, auth, retries and full loading/error states. Pick it when a screen must consume an API."
keywords_th: ["เชื่อมต่อ API หน้าเว็บ", "เรียก REST API", "แก้ CORS error", "ดึงข้อมูลจาก API มาแสดง", "ใส่ token ใน request", "จัดการ error จาก API", "เชื่อม API ภายนอก"]
keywords_en: ["fetch wrapper", "CORS preflight", "bearer token", "rate limit 429", "OpenAPI client", "axios interceptor", "API proxy", "request retry"]
related: ["api-integration", "api-design", "api-testing", "web-security"]
---
# web-api-integration

## When to use
- Wiring a React or Vue screen to a REST or GraphQL backend that needs typed parsing plus loading, empty and error states.
- Adding a third-party API (payments, maps, login) to a page and deciding between a browser-direct call and a backend proxy.
- Fixing CORS failures, 401/429 handling, or stale data after a mutation.

## When NOT to use
- Designing the API contract itself: use `api-design`.
- Testing endpoints with no UI involved: use `api-testing`.

## Procedure
1. Collect the contract: OpenAPI spec or sample responses, base URL per environment, auth scheme (cookie session, bearer token, OAuth2 with PKCE) and documented rate limits. Name anything missing and confirm it.
2. Decide the call path. Any key that grants write access or costs money goes through a server-side proxy; never bundle it into client code.
3. Build one client wrapper (fetch or axios) with an AbortController timeout, base URL from environment config, a JSON-parse guard and a normalized error shape of status, code and message.
4. Check CORS: Access-Control-Allow-Origin, Allow-Headers and Allow-Methods, and the preflight OPTIONS response for non-simple requests. With credentials the origin cannot be a wildcard.
5. Map every UI state: idle, loading, success, empty, error, offline. Retry only idempotent methods (GET, PUT, DELETE) with exponential backoff plus jitter, and honor Retry-After on 429.
6. Dedupe and cache reads with the project's existing query layer, invalidate after mutations, and debounce search inputs.
7. Validate responses at runtime against a schema so API drift fails visibly instead of rendering undefined.
8. Write acceptance criteria per screen, including failure behavior.

## Output
- API client module and typed models.
- Screen code with all states handled.
- Environment template using placeholder variable names only.
- Acceptance checklist per screen.

## Verify
- Throttle to Slow 3G and offline in DevTools; every state renders and recovers.
- Search the built bundle and the Network tab for keys or tokens, including inside URLs.
- Force 401, 429, 500 and malformed JSON with a mock; the UI shows a message and does not crash.
