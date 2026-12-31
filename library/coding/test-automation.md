---
name: test-automation
group: quality-assurance-testing
description: "Turn manual test cases into maintainable automated suites with fixtures, stable locators and CI runs. Pick it to build, structure or stabilize automated tests."
keywords_th: ["เขียน automated test", "ทำเทสอัตโนมัติ", "แก้ flaky test", "ตั้งค่า CI สำหรับเทส", "page object", "สร้าง test framework", "รันเทสอัตโนมัติ"]
keywords_en: ["flaky test", "test pyramid", "page object model", "test fixtures", "CI test pipeline", "test framework design", "automation ROI"]
related: ["unit-testing", "end-to-end-testing", "regression-testing", "ci-cd-pipeline"]
defers_to: ["testplan", "tdd"]
---
# test-automation

## When to use
- Converting a stable manual regression checklist into automated tests.
- Stabilizing a suite with flaky or slow tests that block the pipeline.
- Choosing which layer (unit, API, UI) each automated check belongs to.

## When NOT to use
- Writing tests before the code as a design method: use `tdd`.
- Writing the manual test cases or plan first: use `test-case-generation`.

## Procedure
1. Rank candidates by value: stable behavior, high risk, run often, deterministic; leave one-off or rapidly changing checks manual.
2. Place each check at the lowest viable layer (unit, then API, then UI) following the test pyramid; confirm the project's existing framework and language before choosing tools.
3. Structure the code: shared fixtures for setup and teardown, page-object or screen-object helpers for UI, test data builders, no inter-test dependencies.
4. Use stable locators (roles, labels, test ids), condition-based waits instead of sleeps, and controlled clocks, seeds and mocked external services.
5. Make tests independent and parallel-safe: unique data per test, isolated state, idempotent cleanup.
6. Wire into CI: run fast tests on every commit, slow suites nightly; publish JUnit-style reports, logs, screenshots and traces as artifacts.
7. Measure flakiness by rerunning each new test at least 4 times in CI conditions; quarantine any inconsistent test with a tracked ticket instead of silently retrying.
8. Track pass rate, duration, flaky count and defects caught.

## Output
An automated suite in the repository (tests, fixtures, config, CI job definition) with a coverage-to-requirement map and a short run guide.

## Verify
- Every automated test fails when the behavior it covers is deliberately broken.
- The suite passes repeatedly in a clean CI environment, in random order.
- No hard-coded credentials, sleeps or shared mutable data remain.
