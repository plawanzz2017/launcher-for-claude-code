---
name: api-testing
group: quality-assurance-testing
description: "Design and run functional tests for REST/GraphQL APIs: status codes, schemas, auth, error bodies, idempotency. Pick it to verify an API against its contract."
keywords_th: ["ทดสอบ API", "ทดสอบเอพีไอ", "ตรวจสอบ endpoint", "ทดสอบ REST", "Postman", "ตรวจ response", "ทดสอบ contract"]
keywords_en: ["REST testing", "contract testing", "OpenAPI validation", "Postman Newman", "JSON schema assertion", "status code check", "endpoint test"]
related: ["integration-testing", "api-design", "test-case-generation", "security-testing"]
defers_to: ["testplan"]
---
# api-testing

## When to use
- Verifying each endpoint's status codes, JSON schema and error bodies against an OpenAPI spec before a release.
- Checking auth, pagination and idempotency of POST/PUT/DELETE on a new API version.
- Reproducing a reported 500 or a contract break between two services.

## When NOT to use
- Browser-driven user flows: use `ui-testing` or `end-to-end-testing`.
- Throughput or latency targets: use `load-testing`.

## Procedure
1. Collect the contract (OpenAPI/Swagger, GraphQL schema, or documented endpoints) and confirm the version and environment under test.
2. Enumerate endpoint x method and derive cases: valid, boundary values, missing or extra fields, wrong types, oversized payload, wrong Content-Type.
3. Build an auth matrix: no token, expired token, insufficient scope, another tenant's resource (BOLA/IDOR check).
4. Prepare synthetic test data with setup and teardown per case; read tokens from environment variables, never hard-code them.
5. Run requests with the project's runner (confirm whether it is Postman/Newman, REST Assured, pytest+requests, etc.) and capture status, headers, body and latency.
6. Assert status code, schema validation, required headers, error-body format, and idempotency (repeating PUT/DELETE leaves the same state; duplicate POST behaves as specified).
7. Compare expected vs actual in a table; classify each mismatch as bug, spec gap or environment issue.
8. File each defect with a minimal redacted curl reproduction.

## Output
A case table (ID, endpoint, input, expected), a result table (actual, pass/fail) and a defect list with reproduction requests and spec references.

## Verify
- Every endpoint and method in the spec has at least one positive and one negative case.
- Rerunning the suite on reset data gives identical results.
- Each failure cites the expected value from the spec, not from observed behavior.
