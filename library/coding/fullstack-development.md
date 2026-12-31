---
name: fullstack-development
group: programming-software-engineering
description: "Build or change a feature across UI, API and database in one coherent slice, with contract, migration and tests. Pick it when a change spans more than one layer."
keywords_th: ["พัฒนาเว็บแอปครบวงจร", "เพิ่มฟีเจอร์หน้าบ้านหลังบ้าน", "เชื่อม API กับ frontend", "สร้างระบบ end to end", "แก้ฟีเจอร์ข้ามเลเยอร์", "เขียนเว็บแอป"]
keywords_en: ["full stack feature", "end-to-end feature", "API and UI integration", "vertical slice", "schema migration and endpoint", "client server contract"]
related: ["frontend-development", "backend-development", "api-design", "database-migration"]
defers_to: ["engineering-core", "tdd", "testplan", "ports"]
---
# fullstack-development

## When to use
- A feature needs a new screen, a new or changed endpoint and a schema change (for example an order-status page backed by a new column).
- A front end must be wired to an existing REST or GraphQL backend including authentication and error states.
- A client/server contract mismatch (field names, nullability, pagination, status codes) must be fixed on both sides.

## When NOT to use
- Work touching only one layer: use `frontend-development` or `backend-development`.
- Investigating an unexplained failure: use `debugging`.

## Procedure
1. Read the requirement and the repo: stack, package manifests, routing, ORM or query layer, auth middleware, existing test setup. Confirm framework and version from manifests rather than assuming.
2. Write the contract first: request/response shapes, status codes, error body, auth requirement, pagination. Record it as an OpenAPI fragment or typed interfaces shared by both sides.
3. Design the data change: new tables or columns, nullability, defaults, indexes for the new query path. Write a forward migration plus a rollback and make it backward compatible with the currently deployed code (expand, then contract).
4. Implement bottom-up: migration, data access, service logic with server-side validation, endpoint, then client call and UI states (loading, empty, error, success).
5. Add tests per layer: unit for logic, API test for the contract including 401/403/422 cases, one end-to-end path through the UI.
6. Check security: authorization on every new route (not just authentication), input validation, output encoding, no secrets in client bundles or logs.
7. Run build, lint, type check and the full test suite; exercise the flow manually against a local environment.
8. Update docs: contract, migration notes, env variables, how to run tests.

## Output
A change set covering migration, backend, frontend and tests, plus a short note listing the contract, rollout order, rollback steps and how to run the checks.

## Verify
- Client types and server responses match, including null and error cases, shown by a contract or API test.
- The migration applies on a copy of realistic data, rolls back cleanly, and the previous app version still works against the new schema.
- A user lacking permission receives 403 from the API itself, not just a hidden button.
