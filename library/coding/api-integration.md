---
name: api-integration
group: programming-software-engineering
description: "Integrates a third-party or internal API into code: auth, retries, timeouts, pagination, webhook verification and fixtures. Pick it when connecting to an external service."
keywords_th: ["เชื่อมต่อ api", "เรียก api ภายนอก", "webhook", "retry backoff", "oauth token", "rate limit", "ต่อระบบภายนอก"]
keywords_en: ["third-party api", "webhook signature", "exponential backoff", "oauth2 client credentials", "rate limiting", "sdk wrapper", "api client", "pagination handling"]
related: ["web-api-integration", "api-design", "api-testing", "mcp-integration"]
defers_to: ["engineering-core"]
---
# api-integration

## When to use
- Calling a vendor REST API (billing, shipping, messaging) from an application.
- Receiving vendor webhooks and processing them safely.
- Replacing a brittle ad-hoc HTTP call with a typed client including retries.

## When NOT to use
- The task is designing your own API contract: use `api-design`.
- The target is SAP RFC or BAPI interfaces: use `sap-rfc-integration`.

## Procedure
1. Read the vendor documentation for auth type, rate limits, pagination style, error codes, sandbox availability and versioning; list anything unconfirmed.
2. Load credentials from environment variables or a secret manager; never place keys in code, fixtures or logs.
3. Build a thin client wrapper with explicit connect and read timeouts, a base URL setting and a typed response mapping.
4. Retry only on network errors, 5xx and 429, with exponential backoff plus jitter and a maximum attempt count; honor `Retry-After`; never blindly retry non-idempotent POSTs without an idempotency key.
5. Handle pagination until the cursor or `next` link is exhausted, with a hard page cap.
6. For webhooks, verify the HMAC signature over the raw body with constant-time comparison, check the timestamp window, and dedupe by event ID.
7. Test with recorded or hand-written fixtures plus failure cases (timeout, 429, malformed JSON); redact tokens in logs.

## Output
The client module, configuration list (names only), fixtures and tests, and a note on rate-limit and failure behavior.

## Verify
- Tests cover 429, 5xx, timeout and invalid payload paths.
- A replayed webhook and a bad signature are both rejected.
- Searching the diff and logs finds no token or secret value.
