---
name: test-strategy
group: quality-assurance-testing
description: "Defines the overall testing approach for a product or program: risk-based priorities, test levels, environments, entry/exit criteria and metrics. Use before detailed plans exist."
keywords_th: ["กลยุทธ์การทดสอบ", "แนวทางทดสอบระบบ", "ทดสอบตามความเสี่ยง", "ระดับการทดสอบ", "เกณฑ์ผ่านการทดสอบ", "วางกลยุทธ์ QA"]
keywords_en: ["risk-based testing", "test approach", "test pyramid", "test levels", "exit criteria", "QA strategy", "test automation scope"]
related: ["test-plan", "test-automation", "requirements-traceability", "test-reporting"]
defers_to: ["testplan"]
---
# test-strategy

## When to use
- A new product or major rewrite needs an agreed testing approach before any test cases are written.
- Stakeholders disagree on how much to automate versus test manually.
- An audit or release gate asks why certain areas get less testing than others.

## When NOT to use
- Scheduling and scoping tests for one release: use `test-plan`.
- Writing concrete cases for one feature: use `test-case-generation`.

## Procedure
1. Collect requirements, architecture, past defect data and regulatory constraints; list what must be confirmed with the owner.
2. Build a risk register per feature: score likelihood (1-5) x impact (1-5) and rank; high scores get deeper techniques.
3. Assign test levels (unit, integration, end-to-end, performance, security, accessibility) to each risk, following a pyramid shape: many fast unit tests, fewer integration tests, few UI journeys.
4. Decide automation criteria: stable, repeatable, high-run-frequency cases are automated; exploratory and one-off checks stay manual.
5. Define environments and test data rules: which environment is used per level, masked data only, and no write tests against production.
6. Set entry and exit criteria, e.g. no open severity-1 defects, agreed pass rate, requirement coverage threshold.
7. Choose metrics: defect escape rate, requirement coverage, flaky-test rate, mean time to detect.
8. Record assumptions, out-of-scope items and ownership per level.

## Output
A strategy document: risk ranking table, level-to-risk matrix, automation policy, environment and data rules, exit criteria, metrics and open items.

## Verify
- Every high-risk item maps to at least one test level and technique.
- Exit criteria are measurable, not wording like "good quality".
- Out-of-scope items and assumptions are written down and approved by an owner.
