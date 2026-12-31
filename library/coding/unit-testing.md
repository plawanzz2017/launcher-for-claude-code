---
name: unit-testing
group: quality-assurance-testing
description: "Writes isolated, deterministic unit tests for functions and classes using Arrange-Act-Assert, mocks for boundaries and branch coverage review. Use when verifying logic at the smallest level."
keywords_th: ["เขียน unit test", "ทดสอบฟังก์ชัน", "ทดสอบระดับหน่วย", "mock ข้อมูล", "ความครอบคลุมโค้ด", "ทดสอบ logic", "เพิ่ม test ให้โค้ด"]
keywords_en: ["unit tests", "arrange act assert", "mocking stubs", "branch coverage", "test fixtures", "pytest jest", "parameterized tests"]
related: ["test-case-generation", "integration-testing", "test-automation", "regression-testing"]
defers_to: ["tdd", "engineering-core"]
---
# unit-testing

## When to use
- A new function or class with branching logic has no tests.
- A bug was fixed and a test must lock in the corrected behaviour.
- Coverage reports show untested branches in business rules or calculations.

## When NOT to use
- Verifying interaction between modules, database or API: use `integration-testing`.
- Full user-journey checks through the UI: use `end-to-end-testing`.

## Procedure
1. Read the unit and list its behaviours: normal paths, each branch, boundaries, error and exception paths.
2. Find the project's existing test framework and conventions (e.g. pytest, unittest, Jest, JUnit, xUnit) and follow them; confirm which one applies.
3. Name tests by behaviour, e.g. `returns_zero_when_cart_empty`, and structure each as Arrange, Act, Assert with one reason to fail.
4. Isolate the unit: replace network, clock, filesystem, randomness and database with stubs or fakes; fix seeds and inject time.
5. Use parameterized cases for boundary tables; compare floats with a tolerance and money with exact decimals.
6. Assert on outputs and observable side effects, not private implementation details.
7. Run the suite, then check branch coverage and review uncovered branches; coverage percentage alone is not the goal.
8. Confirm a new test fails when the behaviour is broken (temporarily mutate the code or revert the fix).

## Output
Test files placed per project convention, a run log with pass/fail counts, and a coverage summary listing uncovered branches with reasons.

## Verify
- Tests pass repeatedly in random order with no shared state.
- A deliberate bug in the unit makes at least one test fail.
- No test touches a real network, production database or system clock.
