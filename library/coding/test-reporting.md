---
name: test-reporting
group: quality-assurance-testing
description: "Produce test execution reports with pass/fail/blocked counts, coverage, requirement traceability, defect status, and risk. Use at cycle end or when stakeholders ask for test status."
keywords_th: ["รายงานผลการทดสอบ", "สรุปผลเทสต์", "อัตราผ่านการทดสอบ", "ความครอบคลุมการทดสอบ", "รายงานสถานะ QA", "ตามรอยความต้องการ"]
keywords_en: ["test summary report", "test execution status", "pass rate", "requirements traceability", "test coverage report", "flaky tests"]
related: ["release-validation", "defect-analysis", "test-plan", "chart-generator"]
---
# test-reporting

## When to use
- A test cycle ended and management needs a summary with a clear recommendation.
- A daily or weekly status during execution must show progress against plan.
- An auditor or client requests traceability from requirements to test results.

## When NOT to use
- Deciding whether to ship: use `release-validation`.
- Designing the test cases themselves: use `test-case-generation`.

## Procedure
1. Pull raw results from the test management tool or CI output (JUnit XML or equivalent); do not retype numbers.
2. Count by status: passed, failed, blocked, skipped, not run. Compute execution rate = executed / planned and pass rate = passed / executed; state the denominators.
3. Map results to requirements or user stories; list requirements with no test or with failing tests.
4. Report coverage with its type (requirements, code line/branch, risk area) and source; never mix types in one figure.
5. Summarize defects by severity and status, new vs closed in the period, and oldest open items.
6. Identify flaky tests (pass and fail on the same build) separately; do not count them as stable passes.
7. List blockers, environment issues, and untested areas with their risk.
8. Give a status (on track, at risk, off track) with a one-line reason.

## Output
A report with a headline status, metric table, traceability gaps, defect summary, risks, and next steps, plus the underlying data export.

## Verify
- Passed + failed + blocked + skipped + not run equals the planned total.
- Every percentage states its numerator and denominator.
- Failed tests in the report each link to a defect ID or a triage note.
