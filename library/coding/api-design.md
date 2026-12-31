---
name: api-design
group: programming-software-engineering
description: "Designs HTTP/REST API contracts in OpenAPI 3.x: resources, status codes, pagination, errors, versioning and auth. Pick it before building or changing an endpoint set."
keywords_th: ["ออกแบบ api", "openapi swagger", "rest api", "versioning api", "รูปแบบ error response", "pagination", "สัญญา api"]
keywords_en: ["openapi", "rest design", "swagger spec", "problem details", "cursor pagination", "api versioning", "idempotency key", "breaking change"]
related: ["api-integration", "api-testing", "backend-development", "web-api-integration"]
defers_to: ["engineering-core"]
---
# api-design

## When to use
- Defining a new set of endpoints before any implementation starts.
- Reviewing a proposed API change to decide whether it is breaking.
- Standardizing error format, pagination and versioning across services.

## When NOT to use
- The job is consuming a third-party API: use `api-integration`.
- The job is writing endpoint test suites: use `api-testing`.

## Procedure
1. List consumers and use cases first; confirm existing conventions in current specs before inventing new ones.
2. Model resources as nouns with consistent plural naming; map operations to methods (GET safe, PUT/DELETE idempotent, POST for creation or actions).
3. Choose status codes deliberately: 201 with `Location`, 204, 400 vs 422, 401 vs 403, 404, 409, 429 with `Retry-After`.
4. Define one error schema, such as RFC 9457 problem details, with a stable machine-readable code.
5. Specify pagination (cursor preferred for changing data), filtering and sorting parameters, plus maximum page size.
6. Require an `Idempotency-Key` header for non-idempotent POSTs that create payments or orders.
7. Write the OpenAPI 3.x document with schemas, examples, auth scheme and scopes; lint it with Spectral if the project uses it.
8. Compare against the previous spec with a diff tool such as oasdiff to classify breaking changes, and choose a versioning and deprecation policy.

## Output
An OpenAPI document, a one-page decision list (naming, errors, pagination, versioning, auth), and a breaking-change report against the prior version.

## Verify
- The spec validates and every operation has request, success and error examples.
- Each authenticated operation declares scopes, and object-level authorization is stated.
- The diff report shows no unlisted breaking change.
