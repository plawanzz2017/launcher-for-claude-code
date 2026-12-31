---
name: integration-testing
group: quality-assurance-testing
description: "Tests how modules, services, databases and external APIs work together: contract checks, seeded data, rollback and failure paths. Use when unit tests pass but interfaces may break."
keywords_th: ["ทดสอบการเชื่อมต่อระบบ", "integration test", "ทดสอบ API กับฐานข้อมูล", "ทดสอบระหว่างโมดูล", "ทดสอบ interface", "contract test"]
keywords_en: ["service integration", "contract testing", "database integration test", "API contract", "test containers", "interface testing", "stubbed third-party"]
related: ["unit-testing", "api-testing", "end-to-end-testing", "regression-testing"]
defers_to: ["testplan"]
---
# integration-testing

## When to use
- A service reads or writes a database and the queries, transactions and migrations must be proven together.
- Two internal modules or microservices exchange payloads and the contract may drift.
- A third-party API is integrated and its error, timeout and retry behaviour must be exercised.

## When NOT to use
- Logic that can be proven in isolation with fakes: use `unit-testing`.
- Complete user journeys across the UI: use `end-to-end-testing`.

## Procedure
1. Map the integration points from the architecture: caller, callee, protocol, payload schema, auth and owner; list unknowns to confirm.
2. Choose the environment: a dedicated DEV or disposable database; never run write tests against production.
3. Seed known data through fixtures or scripts, and make each test clean up or run inside a rolled-back transaction.
4. Test the happy path across the boundary, then schema violations, missing fields, wrong types, duplicates and constraint failures.
5. Simulate failures: timeout, HTTP 4xx/5xx, connection drop, partial writes; check retries, idempotency and error mapping.
6. For external services, use sandbox accounts or recorded stubs and add a consumer contract check against the provider schema.
7. Verify side effects in the data store and messages, not only the response code.
8. Run the suite in CI order and in isolation; log the environment versions used.

## Output
Integration test suite, an interface-by-interface coverage table, seed/cleanup scripts and a run report with failures and their evidence.

## Verify
- Tests leave the database in its original state after the run.
- At least one failure-path test exists per integration point.
- Assertions check stored data or emitted messages, not just status codes.
