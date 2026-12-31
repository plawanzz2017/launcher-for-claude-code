---
name: release-validation
group: quality-assurance-testing
description: "Run a go/no-go validation of a release candidate against exit criteria: smoke, regression, migration, rollback, open defects. Use before a build is approved for release."
keywords_th: ["ตรวจสอบก่อนปล่อยเวอร์ชัน", "ตัดสินใจ go no-go", "เกณฑ์ผ่านการทดสอบ", "smoke test", "ทดสอบ release candidate", "ย้อนกลับเวอร์ชัน"]
keywords_en: ["go/no-go", "release candidate", "exit criteria", "smoke test", "rollback test", "release sign-off"]
related: ["release-management", "regression-testing", "test-reporting", "test-strategy"]
defers_to: ["testplan"]
---
# release-validation

## When to use
- A release candidate is built and the team must decide go or no-go.
- A hotfix needs a minimal but defensible validation scope.
- A stakeholder asks for evidence that a release meets agreed exit criteria.

## When NOT to use
- Planning the release schedule and communication: use `release-management`.
- Writing the overall test approach: use `test-strategy`.

## Procedure
1. Obtain the agreed exit criteria (e.g. zero open critical/high defects, regression pass threshold, performance targets). If none exist, list proposed ones and mark them as needing sign-off.
2. Identify the exact artifact under test: version, build number, and checksum. Confirm the same artifact will be deployed.
3. Confirm the validation environment mirrors target configuration (versions, config flags, data volume); list known differences.
4. Run smoke tests on critical paths, then the regression suite; record executed, passed, failed, blocked, not run.
5. Validate upgrade path: database migration on a copy of realistic data, plus backward compatibility of APIs and config.
6. Test rollback: restore previous version and confirm data integrity after rollback.
7. Review all open defects with severity and workaround; require a named risk owner for each accepted one.
8. Record the decision as Go, Conditional Go, or No-Go with reasons.

## Output
A release validation report: artifact ID, environment, criteria vs result table, open-defect risk list, rollback result, and signed decision.

## Verify
- The tested artifact checksum equals the one to be released.
- Every exit criterion has a recorded result, not an assumption.
- Rollback was actually executed, not only documented.
