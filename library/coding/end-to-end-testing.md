---
name: end-to-end-testing
group: quality-assurance-testing
description: "Designs and runs end-to-end tests of critical user journeys through the real UI, backend and data, with stable selectors and isolated test data. Use for pre-release journey validation."
keywords_th: ["ทดสอบ end-to-end", "ทดสอบ user journey", "ทดสอบทั้งระบบ", "ทดสอบผ่านหน้าจอ", "e2e test", "ทดสอบขั้นตอนการใช้งานจริง"]
keywords_en: ["e2e tests", "user journey testing", "browser automation tests", "Playwright Cypress", "smoke test", "flaky tests", "critical path"]
related: ["integration-testing", "ui-testing", "regression-testing", "test-automation"]
defers_to: ["testplan"]
---
# end-to-end-testing

## When to use
- Before a release, the sign-up, login, checkout or approval journey must be proven working from the user's view.
- A change touches several layers and only a full path can show the pieces fit.
- A smoke suite is needed to gate deployments to the DEV environment.

## When NOT to use
- Checking one component's visual or interaction details: use `ui-testing`.
- Checking a service-to-database or API contract: use `integration-testing`.

## Procedure
1. List the critical journeys by business risk and usage; keep the E2E set small (about 5-15) because each is slow and costly to maintain.
2. Write each journey as steps with the starting state, actions, and observable end state in both UI and data.
3. Choose the driver already used by the project (e.g. Playwright, Cypress, Selenium); confirm before adding a new tool.
4. Use stable selectors such as test IDs or accessible roles, not CSS position or text that changes.
5. Create isolated test data and accounts per run, with unique identifiers; never use real customer data or production.
6. Replace waits with explicit conditions on elements or network responses; avoid fixed sleeps.
7. Capture screenshots, traces and logs on failure; run failed tests several times to separate real defects from flakiness.
8. Quarantine and track flaky tests with an owner instead of silently retrying.

## Output
Journey specifications, automated E2E scripts, a run report with pass/fail per journey, evidence for failures and a flaky-test list.

## Verify
- Each journey asserts the final data state, not only that a page loaded.
- The suite passes on three consecutive runs from clean data.
- No test depends on another test's leftover data or order.
